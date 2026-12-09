#!/usr/bin/env python3
"""BoB's live monitor: watch each feature's phases and send actions back to Claude Code.

  python3 scripts/bob-monitor.py --project ~/Commonplace [--project …] [--port 4191] [--permission-mode acceptEdits]

Serves scripts/monitor/ on 127.0.0.1 only. Reads .sdlc/*/progress.yaml on every refresh, and runs each
action as a headless `claude -p` in the project folder (see bob_actions.py). See bob/resources/monitor.md.
"""
import argparse
import glob
import json
import os
import secrets
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bob_actions import Runs, build_prompt, skills_installed  # noqa: E402
from bob_records import parallel_waves, read_features  # noqa: E402

STATIC = os.path.join(os.path.dirname(os.path.realpath(__file__)), "monitor")
TYPES = {".html": "text/html", ".css": "text/css", ".mjs": "text/javascript", ".js": "text/javascript"}
WAITING = ("wait", "blocked", "asked", "needs_user")


def live_state(project, feature):
    """What the page needs beyond read_features: what's waiting on the user, and whether the loop can run."""
    folder = os.path.join(project, ".sdlc", feature)
    try:
        with open(os.path.join(folder, "progress.yaml")) as f:
            progress = yaml.safe_load(f) or {}
    except (OSError, yaml.YAMLError):
        progress = {}  # read_features already reports a broken record on the feature itself
    return {"waiting": waiting_on_user(progress), "loop": loop_readiness(folder, progress)}


def loop_readiness(folder, progress):
    """Why BoB's agentic loop can't run yet (resources/loops.md), or None when it can."""
    phases = progress.get("phases") or {}
    prototype = phases.get("prototype") if isinstance(phases.get("prototype"), dict) else {}
    if not prototype.get("signed_off"):
        return "the prototype isn't signed off yet"
    if (progress.get("autonomy") or {}).get("mode", "conservative") == "conservative":
        return "the feature is in conservative mode; loops need moderate or aggressive"
    if not os.path.isfile(os.path.join(folder, "goal-contract.yaml")):
        return "there's no goal-contract.yaml for the arbiter yet"
    return None


def waiting_on_user(progress):
    """Phases marked waiting, and gate questions not yet answered."""
    items = []
    for name, phase in (progress.get("phases") or {}).items():
        status = str((phase or {}).get("status", "")) if isinstance(phase, dict) else ""
        if any(word in status for word in WAITING):
            items.append(f"{name}: {status}")
    items += stopped_tasks(progress)
    for entry in progress.get("autonomy_log") or []:
        if isinstance(entry, dict) and entry.get("decision") in ("ask", "outside") and not entry.get("answered"):
            items.append(f"{entry.get('gate', 'gate')}: {entry.get('reason', 'waiting for you')}")
    return items


def stopped_tasks(progress):
    """Parallel-build tasks that used up their attempts and wait on the user (parallel-build.md §7)."""
    build = (progress.get("phases") or {}).get("build")
    waves = parallel_waves(build if isinstance(build, dict) else {}) or []
    return [f"wave {w['id']} {t['id']}: {t['reason'] or t['result']}"
            for w in waves for t in w["tasks"] if t["result"] in ("escalated", "stopped")]


def snapshot(projects):
    result = []
    for project in projects:
        features = read_features(project)
        for f in features:
            if "error" not in f:
                f.update(live_state(project, f["name"]))
        result.append({"path": project, "name": os.path.basename(project), "features": features,
                       "skills_installed": skills_installed(project)})
    return result


class Handler(BaseHTTPRequestHandler):
    projects, runs, token = [], None, ""

    def do_GET(self):
        url = urlparse(self.path)
        if url.path == "/api/state":
            return self.authorised() and self.send_json({"projects": snapshot(self.projects), "runs": self.runs.list()})
        name = "index.html" if url.path == "/" else url.path.lstrip("/")
        self.send_static(name)

    def do_POST(self):
        if not self.authorised():
            return
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        except (ValueError, json.JSONDecodeError):
            return self.send_json({"error": "the request body is not JSON"}, 400)
        if self.path == "/api/runs":
            return self.start_run(body)
        if self.path == "/api/runs/stop":
            return self.send_json({"stopped": self.runs.stop(body.get("id"))})
        self.send_json({"error": "not found"}, 404)

    def start_run(self, body):
        project = body.get("project")
        if project not in self.projects:
            return self.send_json({"error": "that project isn't one this monitor was started with"}, 400)
        if not skills_installed(project):
            return self.send_json({"error": "BoB skills aren't installed: link them into ~/.claude/skills (see monitor.md)"}, 409)
        try:
            prompt = build_prompt(body.get("action"), body.get("feature"), body.get("phase", ""), (body.get("text") or "").strip())
        except ValueError as error:
            return self.send_json({"error": str(error)}, 400)
        try:
            run = self.runs.start(project, body.get("feature") or "(new)", body["action"], prompt)
        except OSError as error:
            return self.send_json({"error": f"could not start claude: {error}"}, 500)
        self.send_json(run, 201)

    def authorised(self):
        # A token plus a same-origin check, so another site open in the browser can't trigger runs.
        origin = self.headers.get("Origin")
        same_origin = origin in (None, f"http://{self.headers.get('Host')}")
        if self.headers.get("X-Bob-Token") == self.token and same_origin:
            return True
        self.send_json({"error": "missing or wrong token: open the URL the monitor printed"}, 403)
        return False

    def send_static(self, name):
        path = os.path.realpath(os.path.join(STATIC, name))
        ext = os.path.splitext(path)[1]
        if not path.startswith(STATIC + os.sep) or ext not in TYPES or not os.path.isfile(path):
            return self.send_json({"error": "not found"}, 404)
        with open(path, "rb") as f:
            self.send_bytes(f.read(), TYPES[ext])

    def send_json(self, value, status=200):
        self.send_bytes(json.dumps(value, default=str).encode(), "application/json", status)
        return True

    def send_bytes(self, data, kind, status=200):
        self.send_response(status)
        self.send_header("Content-Type", f"{kind}; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass  # the page shows runs; request lines would only drown the printed URL


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--project", action="append", required=True, help="a project folder with .sdlc/ (repeatable)")
    parser.add_argument("--port", type=int, default=4191)
    parser.add_argument("--permission-mode", default="acceptEdits", help="passed to each `claude -p` run")
    args = parser.parse_args()
    projects = [os.path.realpath(os.path.expanduser(p)) for p in args.project]
    missing = [p for p in projects if not glob.glob(os.path.join(p, ".sdlc"))]
    if missing:
        parser.error(f"no .sdlc/ folder in: {', '.join(missing)}")
    Handler.projects, Handler.runs, Handler.token = projects, Runs(args.permission_mode), secrets.token_urlsafe(24)
    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    print(f"BoB monitor: http://127.0.0.1:{args.port}/#token={Handler.token}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
