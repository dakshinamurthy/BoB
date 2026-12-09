"""Reads and appends a feature's events.jsonl. The format is in bob/resources/events.md §1."""
import datetime
import json
import os
import sys


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def read_events(path):
    if not os.path.exists(path):
        return []
    events = []
    with open(path) as f:
        for number, line in enumerate(f, 1):
            if not line.strip():
                continue
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError as error:
                sys.exit(f"{path}:{number}: not valid JSON ({error.msg})")
    return events


def write_events(path, events, mode):
    with open(path, mode) as f:
        for event in events:
            f.write(json.dumps(event) + "\n")


def append_new(path, events):
    """Append the events whose (type, ref) isn't in the log yet; return the ones written."""
    seen = {(e.get("type"), e.get("ref")) for e in read_events(path)}
    new = []
    for event in events:
        key = (event["type"], event["ref"])
        if key not in seen:
            seen.add(key)
            new.append(event)
    write_events(path, new, "a")
    return new
