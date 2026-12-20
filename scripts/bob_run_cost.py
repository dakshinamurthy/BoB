"""What one run cost in money, measured from the Claude Code session logs of the run's working folders.

Every model call in a session log carries its model and token usage. This prices the calls made inside the run's
time window, in the repository or its worktrees, at each model's list price. It measures; it does not estimate.
"""
import datetime as dt
import glob
import json
import os
import subprocess

# BOB_SESSIONS_DIR points elsewhere, for tests or a copy of another machine's logs.
DEFAULT_SESSIONS = os.environ.get("BOB_SESSIONS_DIR") or os.path.expanduser("~/.claude/projects")

# US dollars per million tokens, Anthropic first-party list prices (claude-api skill, cached 2026-11-03).
# Cache reads are the skill's figure for the 5.x models it lists and 0.1x input for the rest.
# Cache writes are priced at 1.25x input for 5 minutes and 2x for 1 hour, the API's standard multipliers.
PRICES = {
    "claude-fable-5-2": {"input": 8.00, "output": 40.00, "cache_read": 0.20},
    "claude-fable-5-1": {"input": 10.00, "output": 50.00, "cache_read": 1.00},
    "claude-fable-5": {"input": 10.00, "output": 50.00, "cache_read": 1.00},
    "claude-opus-5-5": {"input": 4.00, "output": 20.00, "cache_read": 0.20},
    "claude-opus-5": {"input": 5.00, "output": 25.00, "cache_read": 0.50},
    "claude-opus-4-8": {"input": 5.00, "output": 25.00, "cache_read": 0.50},
    "claude-sonnet-5-5": {"input": 2.00, "output": 10.00, "cache_read": 0.10},
    "claude-sonnet-5": {"input": 2.00, "output": 10.00, "cache_read": 0.20},
    "claude-haiku-5-5": {"input": 0.10, "output": 0.50, "cache_read": 0.01},
}
PRICES_AS_OF = "2026-11-03"


def run_cost(repo, since, until, sessions_dir=None):
    """Dollars and tokens per model for the calls made in the repo's folders between since and until."""
    folders = working_folders(repo)
    calls = model_calls(sessions_dir or os.environ.get("BOB_SESSIONS_DIR") or DEFAULT_SESSIONS, folders, since, until or dt.datetime.now(dt.timezone.utc))
    by_model, unpriced = {}, set()
    for model, usage in calls.values():
        spent = by_model.setdefault(model, {"calls": 0, "tokens": 0, "dollars": 0.0})
        spent["calls"] += 1
        spent["tokens"] += tokens_of(usage)
        price = call_price(model, usage)
        if price is None:
            unpriced.add(model)
        else:
            spent["dollars"] += price
    return {
        "dollars": round(sum(m["dollars"] for m in by_model.values()), 2),
        "tokens": sum(m["tokens"] for m in by_model.values()),
        "by_model": by_model, "unpriced": sorted(unpriced), "prices_as_of": PRICES_AS_OF,
    }


def working_folders(repo):
    """The repo and every worktree of it: agents in a parallel wave work in their own worktrees."""
    folders = {os.path.realpath(repo)}
    listed = subprocess.run(["git", "-C", repo, "worktree", "list", "--porcelain"], capture_output=True, text=True)
    if listed.returncode != 0:
        raise RuntimeError(f"git worktree list failed in {repo}: {listed.stderr.strip()}")
    folders.update(os.path.realpath(line[len("worktree "):]) for line in listed.stdout.splitlines() if line.startswith("worktree "))
    return folders


def model_calls(sessions_dir, folders, since, until):
    """One (model, usage) per model call, keyed by message id.

    Claude Code writes one log line per content block of a reply, each repeating the reply's usage, so counting
    lines would charge a call several times.
    """
    calls = {}
    for path in glob.glob(os.path.join(sessions_dir, "**", "*.jsonl"), recursive=True):
        with open(path) as f:
            for line in f:
                entry = parse(line)
                message = entry.get("message") or {}
                if message.get("usage") and in_run(entry, folders, since, until):
                    calls[message.get("id") or id(entry)] = (message.get("model") or "unknown", message["usage"])
    return calls


def parse(line):
    try:
        return json.loads(line)
    except json.JSONDecodeError:
        return {}  # a half-written last line while a session is live


def in_run(entry, folders, since, until):
    cwd = os.path.realpath(entry.get("cwd") or "/")
    if not any(cwd == folder or cwd.startswith(folder + os.sep) for folder in folders):
        return False
    stamp = entry.get("timestamp")
    if not stamp:
        return False
    at = dt.datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    return since <= at <= until


def tokens_of(usage):
    return sum(usage.get(kind) or 0 for kind in ("input_tokens", "output_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))


def call_price(model, usage):
    """Dollars for one call, or None for a model with no list price here."""
    price = PRICES.get(model)
    if price is None:
        return None
    split = usage.get("cache_creation") or {}
    hour = split.get("ephemeral_1h_input_tokens") or 0
    minutes = (usage.get("cache_creation_input_tokens") or 0) - hour  # the rest, written for 5 minutes
    millions = (
        (usage.get("input_tokens") or 0) * price["input"]
        + (usage.get("output_tokens") or 0) * price["output"]
        + (usage.get("cache_read_input_tokens") or 0) * price["cache_read"]
        + minutes * price["input"] * 1.25 + hour * price["input"] * 2
    )
    return millions / 1e6
