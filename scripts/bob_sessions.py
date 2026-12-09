"""Token use per Claude Code session, read from its log (one JSON line per message), and which feature it worked on."""
import glob
import json
import os
import re
from collections import Counter

FEATURE_PATH = re.compile(r"\.sdlc/([A-Za-z0-9_.-]+)/")


def read_sessions(sessions_dir, cwd_prefixes):
    """Totals per session whose working folder starts with one of the prefixes."""
    sessions = {}
    for path in glob.glob(os.path.join(sessions_dir, "*", "*.jsonl")):
        totals = scan_session(path, cwd_prefixes)
        if totals:
            sessions[os.path.basename(path)[:8]] = totals
    # A sub-agent's log sits at <project>/<session id>/subagents/; its tokens belong to the session that started it.
    for path in glob.glob(os.path.join(sessions_dir, "*", "*", "subagents", "*.jsonl")):
        totals = scan_session(path, cwd_prefixes)
        parent = os.path.basename(os.path.dirname(os.path.dirname(path)))[:8]
        if totals and parent in sessions:
            add_subagent(sessions[parent], totals)
    return sessions


def add_subagent(session, agent):
    session["subagents"].update(agent["usage"])
    session["subagents"]["agents"] += 1
    session["features"].update(agent["features"])


def scan_session(path, cwd_prefixes):
    totals = {"usage": Counter(), "tools": Counter(), "results": Counter(), "features": Counter(), "subagents": Counter(), "first": None, "last": None}
    names, matched = {}, False
    with open(path) as f:
        for line in f:
            try:
                entry = json.loads(line)
            except json.JSONDecodeError:
                continue  # a half-written last line while the session is live
            matched = matched or any((entry.get("cwd") or "").startswith(p) for p in cwd_prefixes)
            stamp = entry.get("timestamp")
            totals["first"], totals["last"] = totals["first"] or stamp, stamp or totals["last"]
            count_entry(entry, totals, names)
    if not matched or not totals["usage"]:
        return None
    return totals


def count_entry(entry, totals, names):
    message = entry.get("message") or {}
    usage = message.get("usage") or {}
    if usage:
        totals["usage"]["turns"] += 1  # one model call; each re-reads the whole context so far
    if entry.get("isCompactSummary"):
        totals["usage"]["compactions"] += 1  # the context filled up and was summarised
    for key, value in usage.items():
        if isinstance(value, int):
            totals["usage"][key] += value
    for block in message.get("content") or []:
        if not isinstance(block, dict):
            continue
        if block.get("type") == "tool_use":
            names[block.get("id")] = block.get("name", "?")
            totals["tools"][block.get("name", "?")] += 1
            for slug in FEATURE_PATH.findall(json.dumps(block.get("input"))):
                totals["features"][slug] += 1
        elif block.get("type") == "tool_result":
            # What a tool sent back is read in on every later turn, so its size is the cost driver.
            totals["results"][names.get(block.get("tool_use_id"), "?")] += len(json.dumps(block.get("content")))


TOKEN_KINDS = ("output_tokens", "input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")


def total(t):
    """Every token of a session, its sub-agents' included."""
    return sum(t["usage"][kind] for kind in TOKEN_KINDS) + subagent_total(t)


def subagent_total(t):
    return sum(t["subagents"][kind] for kind in TOKEN_KINDS)


def tokens_per_feature(features, sessions):
    """Tokens charged to each feature: sessions its record names, else the feature a session touched most.

    A session that worked on several features is charged whole to one of them; that is why metrics.md
    asks for one feature per session.
    """
    charged = Counter()
    named = {sid: f["name"] for f in features for sid in f.get("sessions", [])}
    for sid, t in sessions.items():
        owner = named.get(sid) or (t["features"].most_common(1)[0][0] if t["features"] else None)
        if owner:
            charged[owner] += total(t)
    return charged


def advice(totals):
    """Plain suggestions from the numbers, each tied to the evidence that triggers it."""
    u, tips = totals["usage"], []
    read, created = u["cache_read_input_tokens"], u["cache_creation_input_tokens"]
    turns = max(u["turns"], 1)
    if read > 0.9 * total(totals):
        tips.append(f"{read / total(totals):.0%} of tokens are the conversation re-read: {turns:,} model calls averaging {read // turns:,} tokens of context each. Start a new session at each phase; hand off through the feature folder (economy.md §4).")
    if u["compactions"]:
        tips.append(f"The context filled up and was summarised {u['compactions']} time(s). Hand off to a new session at the first one (economy.md §4).")
    if subagent_total(totals) > 0.2 * total(totals):
        agents, calls = totals["subagents"]["agents"], max(totals["subagents"]["turns"], 1)
        tips.append(f"{agents} sub-agents used {subagent_total(totals) / total(totals):.0%} of the tokens, averaging {totals['subagents']['cache_read_input_tokens'] // calls:,} tokens of context per call. Give each one task and a short brief, and turn off connectors the project doesn't use.")
    if created and created > read * 0.25:
        tips.append(f"Cache writes are {created / max(read, 1):.0%} of cache reads: long or restarted sessions rebuild context. Finish a phase in one sitting where you can.")
    shots = totals["tools"].get("mcp__Claude_Browser__computer", 0) + totals["tools"].get("mcp__Claude_Browser__browser_batch", 0)
    if shots > 40:
        tips.append(f"{shots} browser screen actions: prefer page text and DOM checks; screenshots only on request (economy.md).")
    if len(totals["features"]) > 1:
        tips.append(f"Worked on {len(totals['features'])} features ({', '.join(totals['features'])}): each new feature re-reads the others' context. One feature per session.")
    biggest = totals["results"].most_common(3)
    if biggest:
        tips.append("Largest tool output: " + ", ".join(f"{name} {size / 1e6:.1f} MB" for name, size in biggest) + ". Trim output (tail, grep) before it enters context.")
    return tips
