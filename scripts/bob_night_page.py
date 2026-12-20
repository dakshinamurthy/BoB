"""Writes a night's facts (bob_night_report.build_night) as two pages (bob/resources/night-report.md §1).

The brief is for a director and fits one screen: where the mission stands, what to decide, what to hand
an engineer. The detail is for the engineer who is handed it: every task's evidence and every call an
agent made. They are separate files so the brief stays short however much the night built.
"""
import os

ONE_LINER_LIMIT = 80
MARKS = {"completed": "✓", "done": "✓", "skipped": "skipped", "deferred": "deferred", "in_progress": "running",
         "awaiting_user": "⏸ waiting on you", "waiting": "⏸ waiting on you", "blocked": "⏸ blocked"}
# What each watch signal means, in the brief's own words (the rules are in night-report.md §3).
MEANINGS = {
    "tests edited": "changed checks in tests that existed before the run",
    "own tests edited": "changed checks in tests written earlier in this run",
    "outside footprint": "changed files outside the task's agreed footprint",
    "not verified": "landed without a green verify run",
    "untested": "a planned test case is in neither the test code nor the report",
    "unverified claim": "a criterion is ticked with no evidence",
    "unfinished": "did not finish",
    "edge call": "an agent decided a borderline point without asking",
    "no task report": "no task report was saved",
    "records disagree": "tasks.md and progress.yaml give different statuses",
}


def render_brief(night, detail_link):
    """The director's page: status, where the mission stands, what to decide, what to hand an engineer."""
    run = night["run"]
    lines = [f"# Night brief: {run['feature']} · {run['id']}", "", status_line(night)]
    lines += mission_section(night)
    lines += decide_section(night["decide"])
    lines += watch_section(night, detail_link)
    return "\n".join(lines) + "\n"


def status_line(night):
    blocking = sum(1 for row in night["decide"] if row["class"] == "Blocking")
    questions = len(night["decide"]) - blocking
    icon = "🔴 HOLD" if night["status"] == "HOLD" else "🟢 GO"
    return (f"**{icon}** — {count(blocking, 'decision')} holding the feature, {count(questions, 'question')} open, "
            f"{count(len(night['watch']), 'signal')} for an engineer.")


def mission_section(night):
    run, mission, cost = night["run"], night["mission"], night["cost"]
    rows = [("Run", window(run) + f" on `{run['branch']}`")]
    if run.get("ended_because"):
        rows.append(("Stopped because", run["ended_because"]))
    if mission["pipeline"]:
        rows.append(("Pipeline", " · ".join(f"{name} {MARKS.get(status, status)}" for name, status in mission["pipeline"])))
    rows.append(("Tasks", f"{mission['landed']} of {mission['planned']} landed, in {count(len(night['commits']), 'commit')}"))
    rows.append(("Verify", verify_text(mission["verify"])))
    if mission["review"]:
        rows.append(("Review", review_text(mission["review"])))
    rows.append(("Time", used(cost["hours"], cost["hours_budget"], "hours")))
    rows.append(("Cost", money_text(cost)))
    rows.append(("Undeclared work", count(len(night["undeclared"]), "commit") + " naming no task" if night["undeclared"] else "none"))
    return ["", "## 1. Where the mission stands", "", "| | |", "|---|---|"] + [f"| **{name}** | {cell(value)} |" for name, value in rows]


def money_text(cost):
    """Measured dollars from the session logs, with the split by model; the phases' estimate only as a fallback."""
    money = cost["money"]
    if not money["tokens"]:
        estimate = used(f"{cost['tokens']:,}", cost["tokens_budget"], "tokens (estimated)") if cost["tokens"] else None
        return estimate or "no model calls found in the session logs for this run"
    spent = f"${money['dollars']:,.2f}" + (f" of ${cost['money_budget']:,}" if cost.get("money_budget") else "")
    split = ", ".join(f"{model} ${m['dollars']:,.2f}" for model, m in sorted(money["by_model"].items(), key=lambda kv: -kv[1]["dollars"]))
    unpriced = f"; no price for {', '.join(money['unpriced'])}" if money["unpriced"] else ""
    return f"{spent} measured, {money['tokens'] / 1e6:,.1f} M tokens ({split}{unpriced}); list prices of {money['prices_as_of']}"


def verify_text(verify):
    if verify is None:
        return "no verify run recorded"
    state = {True: "green", False: "red", None: "result not stated"}[verify["verified"]]
    return f"{state} ({verify['run']})"


def review_text(review):
    found = ", ".join(f"{number} {severity}" for severity, number in review["findings"].items())
    return review["verdict"].replace("_", " ") + (f": {found}" if found else "")


def decide_section(rows):
    """What only the user can settle: one row each, blocking first, the full text in Notes."""
    lines = ["", f"## 2. Decide ({len(rows)})", ""]
    if not rows:
        return lines + ["Nothing needs your decision."]
    lines += ["| # | Decision | Class | Action |", "|---|---|---|---|"]
    lines += [f"| {number} | {cell(one_line(row['what']))} | {row['class']} | {row['action']} |" for number, row in enumerate(rows, 1)]
    return lines + ["", "### Notes", ""] + [f"{number}. {decide_note(row)}" for number, row in enumerate(rows, 1)]


def decide_note(row):
    """The row's full explanation: the whole text when the table cut it, the detail, and the cost of waiting."""
    parts = [row["what"] if len(row["what"]) > ONE_LINER_LIMIT else None, row.get("detail")]
    if row.get("nothing"):
        parts.append(f"If you do nothing: {row['nothing']}")
    return "".join(sentence(part) for part in parts if part) + f"_(from {row['source']})_"


def sentence(text):
    text = str(text).strip()
    return text + (" " if text.endswith((".", "?", "!")) else ". ")


def watch_section(night, detail_link):
    """Each kind of engineering signal once, so the director can hand the checking on without reading a diff."""
    lines = ["", f"## 3. Hand to an engineer ({len(night['watch'])})", ""]
    if not night["watch"]:
        lines.append("No task raised a signal.")
    else:
        lines += ["| Signal | Class | Tasks |", "|---|---|---|"]
        lines += [f"| {MEANINGS.get(row['signal'], row['signal'])} | {row['class']} | {', '.join(row['tasks'])} |" for row in night["watch"]]
    made = night["decisions"]
    edge = sum(1 for decision in made if decision["verdict"] == "edge")
    lines += ["", f"Agents made {count(len(made), 'call')} on your behalf ({edge} edge). "
                  f"The evidence for every row, task by task: [{detail_link}]({detail_link})."]
    return lines


def render_detail(night, report_dir, brief_link):
    """The engineer's page: every task's evidence, every call an agent made, every commit no task declared."""
    run = night["run"]
    lines = [f"# Night detail: {run['feature']} · {run['id']}", "",
             f"For the engineer checking the work. What to decide is in the brief: [{brief_link}]({brief_link}). "
             "Built from the records and git; the only words from an agent are quoted as **Agent says**."]
    lines += task_section(night["tasks"], run, report_dir)
    lines += decisions_section(night["decisions"])
    lines += undeclared_section(night["undeclared"])
    return "\n".join(lines) + "\n"


def task_section(entries, run, report_dir):
    lines = ["", "## 1. Task by task", ""]
    if not entries:
        return lines + ["No task ran in this window."]
    lines += ["| Task | What it built | Size | Class |", "|---|---|---|---|"]
    lines += [f"| {entry['id']} | {cell(one_line(entry['title']))} | {size(entry)} | {entry['classification']} |" for entry in entries]
    for entry in entries:
        lines += task_notes(entry, run, report_dir)
    return lines


def size(entry):
    changed = sum(change["added"] + change["deleted"] for change in entry["files"])
    return f"{count(len(entry['files']), 'file')}, {changed} lines"


def task_notes(entry, run, report_dir):
    lines = ["", f"### {entry['id']}: {entry['title']}", ""]
    lines += [f"- ⚠ **{kind}:** {detail}" for kind, detail in entry["flags"]]
    lines.append(f"- **Requirements:** {', '.join(entry['requirements']) or 'none named in tasks.md'}")
    lines += criteria_lines(entry["criteria"])
    lines.append(f"- **Tests:** {tests_line(entry)}")
    lines.append(f"- **Commits:** {', '.join(c['sha'][:7] + ' ' + c['subject'] for c in entry['commits']) or 'none in this run'}")
    lines.append("- **Files:** " + (", ".join(f"`{f['path']}` (+{f['added']} −{f['deleted']})" for f in entry["files"]) or "none"))
    lines.append(f"- **Evidence:** {evidence_line(entry, run, report_dir)}")
    lines += [f"- **Agent says:** “{todo}”" for todo in (entry["report"] or {}).get("todos", [])]
    return lines


def criteria_lines(criteria):
    """The count, and only the criteria still open when some are ticked: a wholly unticked list is the plan, not news."""
    ticked = sum(1 for criterion in criteria if criterion["done"])
    lines = [f"- **Criteria:** {ticked} of {len(criteria)} ticked in tasks.md"]
    if 0 < ticked < len(criteria):
        lines += [f"  - open: {criterion['text']}" for criterion in criteria if not criterion["done"]]
    return lines


def tests_line(entry):
    planned = entry["planned_tests"]
    in_code = [test for test in planned if test in entry["tests_in_code"]]
    text = f"{len(in_code)} of {len(planned)} planned test ids appear in the test code it added" if planned else "none planned"
    if entry["report"] is not None:
        text += f"; the task report names {len(entry['report']['tests'])}"
    return text


def evidence_line(entry, run, report_dir):
    found = []
    if entry["report"]:
        found.append(f"[task report]({link(entry['report']['path'], report_dir)})")
    verify = entry["verify"]
    if verify:
        path = os.path.join(run["feature_dir"], verify["run"].rstrip("/"), "report.md")
        found.append(f"[{verify_text(verify)}]({link(path, report_dir)})")
    return ", ".join(found) or "none"


def decisions_section(decisions):
    """The calls agents made alone, edge first, with their reasons in Notes."""
    lines = ["", f"## 2. Calls made on your behalf ({len(decisions)})", ""]
    if not decisions:
        return lines + ["The agents made no calls of their own."]
    lines += ["| # | Call | Class |", "|---|---|---|"]
    lines += [f"| {number} | {cell(one_line(decision.get('proposal')))} | {decision.get('verdict')} |" for number, decision in enumerate(decisions, 1)]
    lines += ["", "### Notes", ""]
    for number, decision in enumerate(decisions, 1):
        goal = f"Goal {decision['goal']}. " if decision.get("goal") else ""
        whole = sentence(decision["proposal"]) if len(str(decision.get("proposal"))) > ONE_LINER_LIMIT else ""
        lines.append(f"{number}. {whole}{goal}Reasons: {'; '.join(decision.get('reasons') or []) or 'none recorded'}.")
    return lines


def undeclared_section(found):
    lines = ["", f"## 3. Work no task declared ({len(found)})", ""]
    if not found:
        return lines + ["Every commit in the run names a task in tasks.md."]
    lines += ["| Commit | Subject | Why |", "|---|---|---|"]
    return lines + [f"| `{item['commit']['sha'][:7]}` | {cell(item['commit']['subject'])} | {cell(item['why'])} |" for item in found]


def window(run):
    text = run["since"].strftime("%Y-%m-%d %H:%M")
    if run["until"]:
        text += f" to {run['until'].strftime('%H:%M')}"
    return f"{text} {run['since'].strftime('%Z')}".strip()


def count(number, noun):
    return f"{number} {noun}" + ("" if number == 1 else "s")


def used(value, limit, unit):
    if not isinstance(limit, (int, float)):
        return f"{value} {unit}, no budget set"
    return f"{value} of {limit:,} {unit}"


def one_line(text, limit=ONE_LINER_LIMIT):
    """A table cell's text: whole when short, else cut with an ellipsis (the Notes list has it whole)."""
    text = str(text or "")
    return text if len(text) <= limit else text[:limit - 1].rstrip() + "…"


def cell(text):
    return str(text or "").replace("|", "\\|").replace("\n", " ")


def link(path, report_dir):
    return os.path.relpath(path, report_dir)
