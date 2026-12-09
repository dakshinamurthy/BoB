#!/usr/bin/env python3
"""BoB's project dashboard: a leadership summary, each feature's flow and leaks, retros, and token use.

  python3 scripts/bob-dashboard.py --project ~/Commonplace [--project …] [--sessions ~/.claude/projects] [--watch 60] --out dashboard.html

Reads each project's .sdlc/*/progress.yaml and retro.md (fields: bob/resources/metrics.md) and Claude
Code's session logs. Writes one self-contained HTML page: no server, no library. See bob/resources/dashboard.md.
"""
import argparse
import html
import os
import statistics
from collections import Counter
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bob_dashboard_page import page_head, write_on_timer  # noqa: E402
from bob_records import PHASES, read_features  # noqa: E402
from bob_scorecard import load as load_scorecard  # noqa: E402
from bob_sessions import advice, read_sessions, subagent_total, tokens_per_feature, total  # noqa: E402

# A leak is flagged when a feature passes one of these; the reasons are in dashboard.md.
LEAKS = {"rework": 3, "waivers": 2, "overridden": 1, "escaped": 1, "flags": 1}


# ---------- leadership summary ----------

def summary(features, charged):
    readable = [f for f in features if "error" not in f]
    shipped = [f for f in readable if f["outcome"] == "shipped"]
    leads = [f["lead_days"] for f in shipped if f["lead_days"] is not None]
    agent = sum(f["gates"]["agent"] for f in readable)
    waits = [f["gates"]["wait_days"] for f in readable if f["gates"]["wait_days"] is not None]
    open_actions = sum((f["retro"] or {}).get("open_actions", 0) for f in features)
    return [
        ("Shipped · thrown away · in progress", f"{len(shipped)} · {count(readable, 'thrown_away')} · {count(readable, 'in_progress')}"),
        ("Median lead time, shipped", f"{statistics.median(leads):.1f} days" if leads else "—"),
        ("Tokens per shipped feature", f"{sum(charged[f['name']] for f in shipped) / len(shipped) / 1e6:,.0f} M" if shipped else "—"),
        ("Escaped defects", str(sum(f["escaped"] for f in readable))),
        ("Escaped defects with no harness update", str(sum(f["unhardened"] for f in readable))),
        ("Bypass and drift flags", str(sum(f["flags"] for f in readable))),
        ("Waiting on people", f"{sum(waits):.1f} days" if waits else "—"),
        ("Agent calls the user reversed", f"{sum(f['gates']['overridden'] for f in readable)} of {agent}"),
        ("Retro actions not landed", str(open_actions)),
    ]


def count(features, outcome):
    return sum(1 for f in features if f["outcome"] == outcome)


def summary_strip(features, charged):
    tiles = "".join(f"<div class='tile'><b>{esc(value)}</b><span>{esc(label)}</span></div>" for label, value in summary(features, charged))
    return f"<div class='strip'>{tiles}</div>"


# ---------- flow ----------

def flow_table(features, charged):
    head = "<tr><th>Feature</th><th>Phases</th><th>Lead time</th><th>Waiting on people</th><th>Rework</th><th>DoD waived</th><th>Reversed</th><th>Escaped</th><th>Guard flags</th><th>Tokens</th></tr>"
    rows = [flow_row(f, charged) for f in features]
    return f"<table>{head}{''.join(rows)}</table>"


def flow_row(f, charged):
    if "error" in f:
        return f"<tr><td>{esc(f['name'])}</td><td colspan='9' class='bad'>{esc(f['error'])}</td></tr>"
    g = f["gates"]
    leaks = {"rework": f["rework"], "waivers": f["waivers"], "overridden": g["overridden"], "escaped": f["escaped"], "flags": f["flags"]}
    cells = "".join(f"<td class='{'leak' if value >= LEAKS[key] else ''}'>{value}</td>" for key, value in leaks.items())
    name = f"{esc(f['name'])}<br><span class='muted'>{esc(f['lane'])} lane · {esc(f['outcome'].replace('_', ' '))}</span>"
    tokens = f"{charged[f['name']] / 1e6:,.0f} M" if charged[f["name"]] else "—"
    return f"<tr><td>{name}</td><td>{phase_bar(f)}{wave_list(f['waves'])}</td><td>{days(f['lead_days'])}</td><td>{days(g['wait_days'])}</td>{cells}<td>{tokens}</td></tr>"


def phase_bar(f):
    """One segment per phase that ran, sized by its duration when both timestamps exist, else equal."""
    ran = [p for p in PHASES if p in f["statuses"]]
    known = [f["durations"][p] for p in ran if f["durations"][p]]
    fallback = (sum(known) / len(known)) if known else 1
    segments = []
    for p in ran:
        width = f["durations"][p] or fallback
        status = f["statuses"][p]
        tip = f"{p}: {status}" + (f", {days(f['durations'][p])}" if f["durations"][p] else "")
        segments.append(f"<span class='seg {css(status)}' style='flex:{width:.3f}' title='{esc(tip)}'>{esc(p[:4])}</span>")
    return f"<div class='bar'>{''.join(segments)}</div>"


def wave_list(waves):
    """A parallel build's waves under the phase bar: one line per wave, one chip per task."""
    if not waves:
        return ""
    lines = []
    for wave in waves:
        chips = "".join(task_chip(t) for t in wave["tasks"])
        clash = f" <span class='leak'>{wave['clashes']} footprint clash</span>" if wave["clashes"] else ""
        lines.append(f"<div class='wave'><span class='muted'>wave {esc(wave['id'])} · {esc(wave['status'])}</span>{chips}{clash}</div>")
    return "".join(lines)


def task_chip(task):
    tip = task["result"] + (f", attempt {task['attempts']}" if task["attempts"] else "") + (f", PR #{task['pr']}" if task["pr"] else "")
    if task["reason"]:
        tip += f": {task['reason']}"
    return f"<span class='seg {css(task['result'])}' title='{esc(tip)}'>{esc(task['id'])}</span>"


def days(value):
    return "—" if value is None else f"{value:.1f} d"


def css(status):
    if status in {"completed", "done", "merged"}:
        return "ok"
    return {"in_progress": "wip", "deferred": "muted", "blocked": "bad", "skipped": "muted",
            "escalated": "bad", "stopped": "bad", "failed": "bad", "pending": "muted"}.get(status, "wip")


# ---------- one feature's scorecard ----------

def scorecards(project, features, charged):
    cards = [scorecard_card(f, load_scorecard(project, f["name"]), charged[f["name"]]) for f in features if "error" not in f]
    return "".join(cards)


def scorecard_card(f, card, tokens):
    if card is None:
        return ""
    groups = [("Before the build", upstream_rows(card["upstream"])), ("While agents built", execution_rows(card["execution"])),
              ("Decisions", decision_rows(card["decisions"])), ("Cost and after", cost_rows(f, card, tokens))]
    body = "".join(f"<div class='group'><h4>{esc(title)}</h4><dl>{''.join(metric(*row) for row in rows)}</dl></div>" for title, rows in groups)
    return f"<details class='card' open><summary>{esc(f['name'])} <span class='muted'>{esc(f['lane'])} lane · {esc(f['outcome'].replace('_', ' '))}</span></summary><div class='groups'>{body}</div></details>"


def metric(label, value, warn=False):
    return f"<div class='{'leak' if warn else ''}'><dt>{esc(label)}</dt><dd>{esc(value)}</dd></div>"


def upstream_rows(u):
    share = u["upstream_share"]
    done, total_phases = u["phases_done"]
    return [
        ("Phases done", f"{done} of {total_phases}"),
        # Under 30% of the time before the build means decisions were left for the agents to make while building.
        ("Time spent before the build", before_build(u), share is not None and share < 0.3),
        ("Prototype rounds", u["prototype_rounds"] or "—", (u["prototype_rounds"] or 0) > 3),
        ("Earlier documents changed later", u["back_propagations"], u["back_propagations"] >= 3),
        ("Definition of done waived", listed(u["dod_waived"]), bool(u["dod_waived"])),
        ("Phases skipped or deferred", listed(u["phases_skipped"]), bool(u["phases_skipped"])),
        ("Review not independent", listed(u["review_not_independent"]), bool(u["review_not_independent"])),
    ]


def before_build(u):
    """The share of phase time spent before the build; just the time itself while the build is still running."""
    before, after = u["days_before_build"], u["days_build_onward"]
    if before is None:
        return "—"
    if u["upstream_share"] is None:
        return f"{hours(before * 24)} so far"
    return f"{u['upstream_share']:.0%} ({hours(before * 24)} of {hours((before + after) * 24)})"


def execution_rows(e):
    done, planned = e["tasks"]
    flags = ", ".join(f"{count} {kind.replace('_', ' ')}" for kind, count in sorted(e["guard_flags"].items())) or "none"
    verified = {None: "not run", True: "all green", False: "red"}[e["verified"]]
    return [
        ("Tasks done", f"{done} of {planned}" if planned else "—"),
        ("Fix loops · attempts · broken", f"{e['loops']} · {e['loop_attempts']} · {e['loops_broken']}", e["loops_broken"] > 0),
        ("Parallel tasks retried · escalated", f"{e['tasks_retried']} · {e['tasks_escalated']}", e["tasks_escalated"] > 0),
        ("Red CI checks", e["ci_red"], e["ci_red"] >= 3),
        ("Bypass and drift flags", flags, bool(e["guard_flags"])),
        ("Verification", verified + (f"; red accepted: {e['accepted_red']}" if e["accepted_red"] else ""), e["verified"] is False or bool(e["accepted_red"])),
        ("Eval release gate (AI features)", e["eval_release"] or "—", str(e["eval_release"]).startswith("accepted_gap")),
        ("Bug fixes", e["fixes"]),
    ]


def decision_rows(d):
    return [
        ("Gates answered by you · by the agent", f"{d['by_user']} · {d['by_agent']}"),
        ("Agent calls you reversed", d["reversed"], d["reversed"] > 0),
        ("Edge calls · sent back to you", f"{d['edge_calls']} · {d['outside_calls']}"),
        ("Work waited on a person", hours(d["wait_total_hours"])),
        # The operating model's target is an answer within 1–2 hours of a critical decision.
        ("Longest wait for an answer", hours(d["wait_longest_hours"]), (d["wait_longest_hours"] or 0) > 2),
        ("Waiting on you now", d["waiting_now"], d["waiting_now"] > 0),
        ("Oldest open question", hours(d["oldest_open_hours"]), (d["oldest_open_hours"] or 0) > 2),
    ]


def cost_rows(f, card, tokens):
    done = card["execution"]["tasks"][0]
    return [
        ("Lead time", days(f["lead_days"])),
        ("Tokens", f"{tokens / 1e6:,.1f} M" if tokens else "—"),
        ("Tokens per finished task", f"{tokens / done / 1e6:,.1f} M" if tokens and done else "—"),
        ("Sessions", len(f["sessions"]) or "—"),
        ("Escaped defects", card["after"]["escaped"], card["after"]["escaped"] > 0),
        ("Escaped with no harness update", card["after"]["no_harness_update"], card["after"]["no_harness_update"] > 0),
    ]


def listed(names):
    return ", ".join(names) or "none"


def hours(value):
    if value is None:
        return "—"
    return f"{value:.1f} h" if value < 48 else f"{value / 24:.1f} d"


# ---------- retros and tokens ----------

def retro_list(features):
    items = []
    for f in features:
        retro = f.get("retro")
        if not retro:
            items.append(f"<li><b>{esc(f['name'])}</b>: <span class='muted'>no retro yet</span></li>")
            continue
        findings = "; ".join(esc(x) for x in retro["findings"])
        items.append(f"<li><b>{esc(f['name'])}</b> ({retro['open_actions']} actions not landed): {findings}</li>")
    return f"<ul>{''.join(items)}</ul>"


def token_table(sessions):
    head = "<tr><th>Session</th><th>From</th><th>To</th><th>Features</th><th>Model calls</th><th>Avg context</th><th>Compactions</th><th>Output</th><th>Cache read</th><th>Sub-agents</th><th>Total</th></tr>"
    rows = []
    for sid, t in sorted(sessions.items(), key=lambda kv: -total(kv[1])):
        u, calls = t["usage"], max(t["usage"]["turns"], 1)
        rows.append(f"<tr><td>{esc(sid)}</td><td>{esc((t['first'] or '')[:10])}</td><td>{esc((t['last'] or '')[:10])}</td><td>{esc(', '.join(t['features']) or '—')}</td>"
                    f"<td>{u['turns']:,}</td><td>{u['cache_read_input_tokens'] // calls:,}</td><td{' class="leak"' if u['compactions'] else ''}>{u['compactions']}</td><td>{u['output_tokens']:,}</td><td>{u['cache_read_input_tokens']:,}</td><td>{subagent_total(t):,}</td><td><b>{total(t):,}</b></td></tr>")
    return f"<table>{head}{''.join(rows)}</table>"


def render(projects, sessions, watch_seconds):
    parts = [page_head(watch_seconds)]
    for project, features in projects.items():
        charged = tokens_per_feature([f for f in features if "error" not in f], sessions)
        parts += [f"<h2>{esc(os.path.basename(project.rstrip('/')))}</h2>", summary_strip(features, charged),
                  "<h3>Flow and leaks</h3>", flow_table(features, charged),
                  "<h3>Feature scorecards</h3>", scorecards(os.path.expanduser(project), features, charged), "<h3>Retros</h3>", retro_list(features)]
    parts.append("<h2>Token use per session</h2>" + token_table(sessions))
    for sid, totals in sorted(sessions.items(), key=lambda kv: -total(kv[1])):
        tips = advice(totals)
        if tips:
            parts.append(f"<h3>Session {esc(sid)}: how to spend less</h3><ul>" + "".join(f"<li>{esc(t)}</li>" for t in tips) + "</ul>")
    return "\n".join(parts) + "</main></body></html>"


def esc(text):
    return html.escape(str(text))


def build_page(args):
    """Read the records afresh and return the page and a one-line note about what it holds."""
    projects = {p: [f for f in read_features(os.path.expanduser(p)) if not args.feature or f["name"] in args.feature] for p in args.project}
    prefixes = [os.path.expanduser(p) for p in args.project + args.session_cwd]
    sessions = read_sessions(args.sessions, prefixes)
    known = {f["name"] for features in projects.values() for f in features}
    for totals in sessions.values():
        # Paths like .sdlc/<feature>/ in BoB's own docs are not features; keep only real ones.
        totals["features"] = Counter({k: v for k, v in totals["features"].items() if k in known})
    return render(projects, sessions, args.watch), f"{sum(len(v) for v in projects.values())} features, {len(sessions)} sessions"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--project", action="append", required=True, help="a project folder with .sdlc/; repeatable")
    parser.add_argument("--sessions", default=os.path.expanduser("~/.claude/projects"), help="Claude Code's session logs")
    parser.add_argument("--session-cwd", action="append", default=[], help="also count sessions started in this folder; repeatable")
    parser.add_argument("--feature", action="append", default=[], help="show only this feature; repeatable")
    parser.add_argument("--watch", type=float, default=0, metavar="SECONDS", help="keep running: rewrite the page this often, and have it reload itself")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    if args.watch < 0 or 0 < args.watch < 5:
        parser.error("--watch needs 5 seconds or more: each rewrite re-reads every session log")
    write_on_timer(args.out, lambda: build_page(args), args.watch)


if __name__ == "__main__":
    main()
