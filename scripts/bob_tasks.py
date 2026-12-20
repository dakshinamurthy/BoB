"""Reads a feature's tasks: tasks.md (bob-plan/templates/tasks.md) and the reports bob-build saves (Step 7).

From tasks.md only the Task Details sections are read: the field table, the acceptance criteria and
Files changed. A field the file doesn't hold is an empty value, never a guess.
"""
import os
import re

HEADING = re.compile(r"^### (T-\d+):\s*(.*)$")
FIELD = re.compile(r"^\|\s*\*\*(.+?)\*\*\s*\|\s*(.*?)\s*\|\s*$")
CRITERION = re.compile(r"^\s*- \[([ xX])\]\s+(.*)$")
CODE_SPAN = re.compile(r"`([^`]+)`")
TEST_ID = re.compile(r"\b(?:TC|E2E|GD)-[A-Z]*-?\d+\b")
EVIDENCED = re.compile(r"^\s*\[x\]\s+.+\s[—-]\s+\S", re.I)


def read_tasks(path):
    """{task id: task} for every ### T-NNN section; empty when the file doesn't exist."""
    if not os.path.exists(path):
        return {}
    with open(path) as f:
        lines = f.read().splitlines()
    tasks, current, section = {}, None, None
    for line in lines:
        heading = HEADING.match(line)
        if heading:
            current = new_task(heading.group(1), heading.group(2).strip())
            tasks[current["id"]] = current
            section = None
            continue
        if current is None:
            continue
        section = read_line(current, line, section)
    return tasks


def new_task(task_id, title):
    return {"id": task_id, "title": title, "fields": {}, "criteria": [], "files_changed": []}


def read_line(task, line, section):
    """Adds what one line holds to the task and returns the section the next line is in."""
    if line.lower().startswith("**acceptance criteria"):
        return "criteria"
    if line.lower().startswith("**files changed"):
        task["files_changed"] += CODE_SPAN.findall(line)
        return "files"
    if line.startswith("**"):
        return None
    field = FIELD.match(line)
    if field:
        task["fields"][field.group(1).strip().lower()] = field.group(2).strip()
        return section
    criterion = CRITERION.match(line)
    if criterion and section == "criteria":
        task["criteria"].append({"done": criterion.group(1) != " ", "text": criterion.group(2).strip()})
    elif section == "files" and line.lstrip().startswith("-"):
        task["files_changed"] += CODE_SPAN.findall(line)
    return section


def footprint(task):
    """The paths in the task's Footprint field, as written there."""
    return CODE_SPAN.findall(task["fields"].get("footprint", ""))


def planned_tests(task):
    """The test ids the task plans, with a range such as "TC-101 to TC-111" written out in full."""
    text = next((value for key, value in task["fields"].items() if key.startswith("test cases")), "")
    tests = []
    for start, end in re.findall(rf"({TEST_ID.pattern})(?:\s+to\s+({TEST_ID.pattern}))?", text):
        tests += test_range(start, end) if end else [start]
    return tests


def test_range(start, end):
    prefix, first = start.rsplit("-", 1)
    end_prefix, last = end.rsplit("-", 1)
    if prefix != end_prefix or int(last) < int(first):
        return [start, end]
    return [f"{prefix}-{number:0{len(first)}d}" for number in range(int(first), int(last) + 1)]


def requirements(task):
    return re.findall(r"\bR-\d+\b", task["fields"].get("requirements", ""))


def read_task_report(path):
    """The parts of a bob-build report (Step 7) the night report checks; None when there is none."""
    if not os.path.exists(path):
        return None
    with open(path) as f:
        lines = f.read().splitlines()
    return {
        "path": path,
        "tests": sorted(set(TEST_ID.findall("\n".join(lines)))),
        "evidenced": sum(1 for line in lines if EVIDENCED.match(line)),
        "todos": open_todos(lines),
    }


def open_todos(lines):
    todos, inside = [], False
    for line in lines:
        if line.startswith("Open TODOs:"):
            inside = True
            line = line[len("Open TODOs:"):]
        elif inside and not line.startswith((" ", "\t")):
            break
        if inside and line.strip() and line.strip().lower() not in ("none", "-"):
            todos.append(line.strip())
    return todos
