"""The status page as markdown (--out) or as ASCII sections for the terminal (bob-status/SKILL.md).

Both read the same rows, built here from bob_status.collect()'s data, so the two never disagree.
"""
import os

from tabulate import tabulate

from bob_status import days_ago

PLACE_HEADS = ("Where", "Branch", "Last commit", "Ahead/behind", "Uncommitted", "PR")
FEATURE_HEADS = ("Feature", "Outcome", "Next phase", "Changed on", "Last hand-off")
WIDTH = 110
TEXT_PLACE_HEADS = ("Where", "Branch", "Last commit", "+/-", "Dirty", "PR")


def title(data):
    return f"Where {os.path.basename(data['project'].rstrip('/'))} stands"


def subtitle(data):
    return f"Generated {data['at']:%Y-%m-%d %H:%M} UTC, compared with {data['base']}. Derived, never edited: run bob-status again to refresh it."


def place_rows(data):
    pr_of = {pr.get("headRefName"): pr for pr in data["prs"]}
    rows = []
    for p in data["places"]:
        pr = pr_of.get((p.get("branch") or "").removeprefix("origin/"))
        age = days_ago(p["last_at"], data["at"])
        rows.append((short_path(p.get("path")), p.get("branch") or "detached",
                     f"{age}d ago: {p['last_subject']}" if age is not None else "—",
                     f"{p['ahead']} / {p['behind']}", str(p["dirty"] or ""), f"#{pr['number']}" if pr else ""))
    return rows


def feature_rows(data):
    active = [f for f in data["features"] if f["outcome"] != "shipped" or f["ahead_on"] or f["waiting"]]
    rows = []
    for f in active:
        handoff = f.get("handoff") if isinstance(f.get("handoff"), dict) else {}
        rows.append((f["slug"], f.get("error") or f["outcome"], f["next_phase"] or "—", ", ".join(f["ahead_on"]) or "—", handoff.get("next", "—")))
    return rows, len(data["features"]) - len(active)


def short_path(path):
    if not path:
        return "not checked out"
    home = os.path.expanduser("~")
    return "~" + path[len(home):] if path.startswith(home) else path


def render(data):
    """Markdown, for --out and for publishing as a page."""
    features, shipped = feature_rows(data)
    lines = [f"# {title(data)}", "", subtitle(data), "", "## Next steps", ""]
    lines += [f"{n}. {s}" for n, s in enumerate(data["steps"], 1)] or ["Nothing waiting: start something new."]
    lines += ["", "## In flight", ""] + markdown_table(PLACE_HEADS, place_rows(data))
    lines += ["", "## Features not finished, or moving on a branch", ""] + markdown_table(FEATURE_HEADS, features)
    lines += ["", f"{shipped} other feature(s) shipped with nothing open."]
    return "\n".join(lines + (["", f"_{data['github_note']}_"] if data["github_note"] else []))


def markdown_table(heads, rows):
    return ["| " + " | ".join(heads) + " |", "|" + "---|" * len(heads)] + ["| " + " | ".join(row) + " |" for row in rows]


def render_text(data):
    """The terminal page: a heading, then tables printed by tabulate in its plain-ASCII psql style."""
    features, shipped = feature_rows(data)
    steps = [(n, plain(s.replace("**", ""))) for n, s in enumerate(data["steps"], 1)] or [("", "Nothing waiting: start something new.")]
    parts = ["\n".join([title(data).upper(), "=" * len(title(data)), subtitle(data)]),
             "NEXT STEPS\n" + table(["#", "Step"], steps, maxcolwidths=[3, WIDTH - 10]),
             "IN FLIGHT\n" + table(TEXT_PLACE_HEADS, cut(place_rows(data), [30, 30, 40, 7, 5, 4])),
             "FEATURES NOT FINISHED, OR MOVING ON A BRANCH\n" + table(FEATURE_HEADS, cut(features, [22, 12, 24, 30, 30])),
             f"{shipped} other feature(s) shipped with nothing open."]
    if data["github_note"]:
        parts.append(f"! {data['github_note']}")
    return "\n\n".join(parts) + "\n"


def table(heads, rows, maxcolwidths=None):
    return tabulate(rows, headers=heads, tablefmt="psql", maxcolwidths=maxcolwidths, disable_numparse=True)


def cut(rows, limits):
    """One line per row: a cell past its limit is cut, a path (the first column) keeping its end."""
    return [[fit(cell, limit, keep_end=(i == 0)) for i, (cell, limit) in enumerate(zip(row, limits))] for row in rows]


def fit(text, limit, keep_end=False):
    text = plain(text)
    if len(text) <= limit:
        return text
    return "..." + text[3 - limit:] if keep_end else text[: limit - 3] + "..."


def plain(text):
    """ASCII only, and the home folder as ~, so the page lines up in any terminal."""
    home = os.path.expanduser("~")
    return str(text).replace(home, "~").replace("\u2014", "-")
