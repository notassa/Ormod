#!/usr/bin/env python3
"""ORMOD helper. Optional: agents can do all of this by hand.

  new run <name>            create a run folder
  new task <name>           add a task to the newest run (or --run 001)
  next                      show where to resume, with the line to paste
  check [--no-tests]        find broken handoffs, oversized files and bad scripts
  dump [--done]             show new ideas in for-ai/, or mark the ones shown as read
  status                    rewrite for-human/PROGRESS.md and HISTORY.md from the runs
  scope <task folder>       compare changed files with the brief's Scope (needs git)
  sync                      rebuild opencode.jsonc from policy.json, and repair hooks after switching system
"""
import argparse
import collections
import concurrent.futures
import fnmatch
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PYTHON = "python" if os.name == "nt" else "python3"
ME = PYTHON + " ormod/bin/ormod.py"
HOOK_FILES = (".claude/settings.json", ".codex/hooks.json", ".gemini/settings.json")
STATUSES = ("ready", "working", "auditing", "repair", "done", "blocked")
ACTIVE = ("working", "auditing", "repair")
APPROACHES = ("direct", "prototype first", "staged")
SECTIONS = ("Goal", "Original request", "Inputs", "Scope", "Done when", "Proof", "Blocked by", "Risk")
LIMITS = {"AGENTS.md": 500, "ormod/rules/CORE.md": 400, "ormod/roles/orchestrator.md": 900,
          "ormod/roles/worker.md": 900, "ormod/roles/auditor.md": 900}
BRIEF_LIMIT = 800
IDEA_STATUSES = ("question", "confirmed", "parked", "planned", "done", "dropped")
GENERATED = ("for-human/PROGRESS.md", "for-human/HISTORY.md")
MAX_WORKERS = 3
INPUT_NOTE = 20000  # tokens. A starting point, not a researched limit. Adjust it to your models.
DUMP_SHOWN = 8000   # tokens. Longer additions are listed by line number instead of printed.


def full(*parts):
    return os.path.join(ROOT, *parts)


def rel(path):
    return os.path.relpath(path, ROOT).replace(os.sep, "/")


def read(path):
    with open(path, encoding="utf-8-sig") as f:
        return f.read()


def write(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def tokens(text):
    return len(text) // 4


def visible(text):
    return re.sub(r"<!--.*?-->", "", text, flags=re.S)


def section(text, title):
    found = re.search(rf"^## {re.escape(title)}[ \t]*\n(.*?)(?=^## |\Z)", visible(text), re.M | re.S)
    return found.group(1).strip() if found else ""


def field(text, name):
    found = re.search(rf"\*\*{re.escape(name)}:\*\*[ \t]*(.*)", text)
    return found.group(1).strip() if found else ""


def items(text):
    """Values from a bullet list or plain lines, with backticks and notes removed."""
    out = []
    for line in text.splitlines():
        line = re.sub(r"^\s*(?:[-*+]|\d+\.)\s+", "", line).strip()
        ticked = re.match(r"`([^`]+)`", line)
        value = ticked.group(1) if ticked else line
        if value and value.lower().rstrip(".") != "none":
            out.append(value.strip().replace("\\", "/"))
    return out


def table(name):
    """Rows of the first Markdown table in a file, without its header. A missing file gives none."""
    if not os.path.isfile(full(name)):
        return []
    lines = [line.strip() for line in visible(read(full(name))).splitlines() if line.strip().startswith("|")]
    rows = [[c.strip() for c in re.split(r"(?<!\\)\|", line)[1:]] for line in lines[1:]]
    rows = [r[:-1] if r and not r[-1] else r for r in rows]
    return [r for r in rows if any(r) and not all(re.fullmatch(r":?-+:?", c) for c in r)]


def one_line(text, limit=160):
    text = re.sub(r"\s+", " ", text).strip()
    return text if len(text) <= limit else text[:limit - 3].rstrip() + "..."


def cell(text):
    return re.sub(r"(?<!\\)\|", r"\|", one_line(text)) or "-"


class Task:
    def __init__(self, folder):
        self.folder, self.name = folder, os.path.basename(folder)
        path = os.path.join(folder, "BRIEF.md")
        self.brief = read(path) if os.path.isfile(path) else None
        self.row = None

    def paper(self, kind, number):
        path = os.path.join(self.folder, f"{kind}-{number}.md")
        return read(path) if os.path.isfile(path) else None

    def report_status(self, number):
        text = self.paper("REPORT", number)
        return field(text, "Status").lower() if text is not None else None

    def verdict(self, number):
        text = self.paper("AUDIT", number)
        return field(text, "Verdict").upper() if text is not None else None

    @property
    def fails(self):
        count = 0
        for name in os.listdir(self.folder):
            found = re.fullmatch(r"AUDIT-(\d+)\.md", name)
            count += bool(found and self.verdict(found.group(1)) == "FAIL")
        return count

    @property
    def scope(self):
        return items(section(self.brief or "", "Scope"))

    @property
    def blockers(self):
        return items(section(self.brief or "", "Blocked by"))


class Run:
    def __init__(self, folder):
        self.folder, self.name = folder, os.path.basename(folder)
        plan, state = os.path.join(folder, "PLAN.md"), os.path.join(folder, "STATE.md")
        self.plan = read(plan) if os.path.isfile(plan) else None
        self.state = read(state) if os.path.isfile(state) else None
        base = os.path.join(folder, "tasks")
        names = sorted(os.listdir(base)) if os.path.isdir(base) else []
        self.tasks = [Task(os.path.join(base, n)) for n in names if os.path.isdir(os.path.join(base, n))]
        self.rows, self.bad_rows = {}, []
        for line in (self.state or "").splitlines():
            if not line.startswith("|") or re.match(r"^\|[\s:|-]+\|?$", line):
                continue
            cells = [c.strip().strip("`") for c in line.strip().strip("|").split("|")]
            if cells[0] == "Task":
                continue
            if len(cells) != 6 or not cells[2].isdigit():
                self.bad_rows.append(line)
                continue
            self.rows[cells[0]] = dict(zip(("task", "status", "round", "seat", "base", "note"), cells))
            self.rows[cells[0]]["round"] = int(cells[2])
        for task in self.tasks:
            task.row = self.rows.get(task.name)

    @property
    def approved(self):
        return field(self.plan or "", "Approved").lower().startswith("yes")

    def find(self, label):
        """Match a blocker by full folder name or by leading number."""
        label = label.split("/")[-1]
        number = re.match(r"(\d+)\b", label)
        for task in self.tasks:
            if task.name == label or (number and task.name.split("-")[0] == number.group(1).zfill(2)):
                return task
        return None

    def waiting_on(self, task):
        waiting = []
        for label in task.blockers:
            other = self.find(label)
            if other is None or not other.row or other.row["status"] != "done":
                waiting.append(label)
        return waiting


def all_runs():
    base = full("ormod", "runs")
    names = sorted(n for n in os.listdir(base) if re.match(r"\d{3}-", n)) if os.path.isdir(base) else []
    return [Run(os.path.join(base, n)) for n in names]


def inside(path, pattern):
    """Is a path covered by one Scope entry?"""
    path, pattern = path.lower(), re.sub(r"^\./", "", pattern.lower())
    if pattern.endswith("/**") or pattern.endswith("/"):
        folder = pattern.rstrip("*").rstrip("/")
        if not re.search(r"[*?\[]", folder):
            return path == folder or path.startswith(folder + "/")
    if not re.search(r"[*?\[]", pattern):
        return path == pattern or path.startswith(pattern + "/")
    return fnmatch.fnmatchcase(path, pattern)


def overlap(a, b):
    """Could two Scope entries touch the same file? Errs towards yes."""
    if inside(a, b) or inside(b, a):
        return True
    wild = [bool(re.search(r"[*?\[]", x)) for x in (a, b)]
    if not any(wild):
        return False
    if all(wild):
        ends = [os.path.splitext(x)[1] for x in (a, b)]
        if ends[0] != ends[1] and not any(re.search(r"[*?\[]", e) or not e for e in ends):
            return False
    heads = [re.split(r"[*?\[]", re.sub(r"^\./", "", x.lower()))[0] for x in (a, b)]
    if wild == [True, False]:
        return heads[1].startswith(heads[0]) and inside(b, a)
    if wild == [False, True]:
        return heads[0].startswith(heads[1]) and inside(a, b)
    return heads[0].startswith(heads[1]) or heads[1].startswith(heads[0])


def kickoff(role, task):
    verb = "do" if role == "worker" else "audit"
    return f"Read ormod/roles/{role}.md, then {verb} {rel(task.folder)}/BRIEF.md"


# --- commands ---------------------------------------------------------------

def template(name, title):
    return read(full("ormod", "templates", name)).replace("{{NAME}}", title)


def slug(text):
    value = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    if not value:
        sys.exit("The name needs at least one letter or number.")
    return value


def cmd_new(args):
    runs = all_runs()
    if args.kind == "run":
        number = int(runs[-1].name[:3]) + 1 if runs else 1
        folder = full("ormod", "runs", f"{number:03d}-{slug(args.name)}")
        os.makedirs(os.path.join(folder, "tasks"))
        for name in ("PLAN.md", "STATE.md"):
            write(os.path.join(folder, name), template(name, args.name))
        print(f"created {rel(folder)}")
        return 0
    chosen = [r for r in runs if r.name.startswith(args.run)] if args.run else runs[-1:]
    if len(chosen) != 1:
        sys.exit("No matching run. Create one first: new run <name>")
    run = chosen[0]
    number = max([int(t.name.split("-")[0]) for t in run.tasks if t.name.split("-")[0].isdigit()] or [0]) + 1
    name = f"{number:02d}-{slug(args.name)}"
    folder = os.path.join(run.folder, "tasks", name)
    os.makedirs(folder)
    write(os.path.join(folder, "BRIEF.md"), template("BRIEF.md", args.name))
    write(os.path.join(run.folder, "STATE.md"), run.state.rstrip("\n") + f"\n| {name} | ready | 1 | - | - | |\n")
    print(f"created {rel(folder)}/BRIEF.md and added it to STATE.md")
    return 0


def cmd_next(_args):
    unfinished = [r for r in all_runs() if not r.tasks or any(not t.row or t.row["status"] != "done" for t in r.tasks)]
    if not unfinished:
        print("No unfinished run. Give the goal to an orchestrator:\n  Read ormod/roles/orchestrator.md and follow it. Goal: <goal>")
        return 0
    run = unfinished[-1]
    print(f"run: {rel(run.folder)}")
    if len(unfinished) > 1:
        print("also unfinished: " + ", ".join(r.name for r in unfinished[:-1]))
    if not run.approved:
        print("The plan is not approved. The orchestrator must finish the briefs and show PLAN.md to the user.")
        return 0
    shown = False
    for task in run.tasks:
        row = task.row
        if not row:
            print(f"- {task.name}: missing from STATE.md. The orchestrator must add it.")
            shown = True
            continue
        n, status, line, why = row["round"], row["status"], None, ""
        if status == "working":
            report = task.report_status(n)
            if report == "complete":
                why, line = "report is complete, ready to audit", kickoff("auditor", task)
            elif report == "blocked":
                why = "worker is blocked, so the orchestrator must read the report"
            else:
                why, line = "if no worker is active, a fresh one continues this round", kickoff("worker", task)
        elif status == "auditing":
            verdict = task.verdict(n)
            if verdict:
                why = f"audit says {verdict}, so the orchestrator must record it"
            else:
                why, line = "waiting for the audit", kickoff("auditor", task)
        elif status == "repair":
            why, line = f"repair round {n}", kickoff("worker", task)
        elif status == "blocked":
            why = "needs the user: " + (row["note"] or "see the latest report or audit")
        elif status == "ready":
            waiting = run.waiting_on(task)
            if waiting:
                continue
            why, line = "ready to start", kickoff("worker", task)
        else:
            continue
        shown = True
        print(f"- {task.name} [{status}, round {n}]: {why}")
        if line:
            print(f"    {line}")
    if not shown:
        print("Every open task waits on another. Check the 'Blocked by' lines.")
    return 0


def generated():
    """Text of the files in GENERATED. The same state always gives the same text."""
    head = "Generated by `ormod.py status`. Do not edit: changes are overwritten.\n"
    needs, now, past = [], [], []
    for run in all_runs():
        done = [t for t in run.tasks if t.row and t.row["status"] == "done"]
        goal = one_line(section(run.plan or "", "Goal"))
        if not run.approved:
            needs.append(f"- Approve or change the plan: `{rel(run.folder)}/PLAN.md`")
        for task in run.tasks:
            if task.row and task.row["status"] == "blocked":
                needs.append(f"- {task.name} is blocked: {one_line(task.row['note']) or 'see its latest report or audit'}")
        if not run.tasks or len(done) < len(run.tasks):
            lines = [f"### {run.name}", "", goal or "No goal written yet.", "", f"{len(done)} of {len(run.tasks)} tasks done.", ""]
            if run.tasks:
                lines += ["| Task | Status | Round |", "|---|---|---|"]
                lines += [f"| {t.name} | {t.row['status'] if t.row else 'missing from STATE.md'} | {t.row['round'] if t.row else '-'} |"
                          for t in run.tasks]
                lines.append("")
            now.append("\n".join(lines))
        if done:
            lines = [f"## {run.name}", ""] + ([goal, ""] if goal else [])
            lines += ["| Task | Result | Rounds | Passed |", "|---|---|---|---|"]
            for task in done:
                date = re.search(r"\d{4}-\d{2}-\d{2}", field(task.paper("AUDIT", task.row["round"]) or "", "Date"))
                lines.append(f"| {task.name} | {cell(section(task.brief or '', 'Goal'))} | {task.row['round']} | {date.group(0) if date else '-'} |")
            past.insert(0, "\n".join(lines) + "\n")
    for row in table("for-human/IDEAS.md"):
        if len(row) == 4 and row[3].lower() == "question":
            needs.append(f"- Idea {row[0]}: {one_line(row[2] or row[1], 300)}")
    progress = (f"# Progress\n\n{head}\n## Needs you\n\n" + ("\n".join(needs) or "Nothing.")
                + "\n\n## Now\n\n" + ("\n".join(now).rstrip("\n") or "No unfinished run.") + "\n")
    history = f"# History\n\nFinished tasks, newest run first. {head}\n" + ("\n".join(past) or "Nothing finished yet.\n")
    return dict(zip(GENERATED, (progress, history)))


def read_loose(path):
    """The user's own notes may come from any editor, so accept the usual encodings."""
    with open(path, "rb") as f:
        data = f.read()
    if data[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return data.decode("utf-16", errors="replace")
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return data.decode("cp1252", errors="replace")


def new_lines(old, new):
    """(line number, text) for lines not seen before. Moved lines are not new. Repeated ones are."""
    seen = collections.Counter(line.strip() for line in old.splitlines())
    out = []
    for number, line in enumerate(new.splitlines(), 1):
        key = line.strip()
        if not key:
            continue
        if seen[key]:
            seen[key] -= 1
        else:
            out.append((number, line.rstrip()))
    return out


def dropped_files():
    """Every file in for-ai/ except dump.md, with a fingerprint. Links are not followed."""
    base, found = full("for-ai"), {}
    for folder, _, names in os.walk(base):
        for name in names:
            path = os.path.join(folder, name)
            key = os.path.relpath(path, base).replace(os.sep, "/")
            if key in ("dump.md", ".gitignore", ".gitkeep") or os.path.islink(path):
                continue
            digest = hashlib.sha256()
            try:
                with open(path, "rb") as f:
                    for block in iter(lambda: f.read(1 << 20), b""):
                        digest.update(block)
                found[key] = [digest.hexdigest(), os.path.getsize(path)]
            except OSError as err:
                print(f"cannot read for-ai/{key}: {err.strerror}")
    return dict(sorted(found.items()))


def cmd_dump(args):
    memory = full("ormod", ".intake")
    seen, pending = os.path.join(memory, "seen.json"), os.path.join(memory, "pending.json")
    if args.done:
        if not os.path.isfile(pending):
            sys.exit("Nothing to mark. Run `dump` first.")
        os.replace(pending, seen)
        print("Marked as read. Anything added since then will show as new.")
        return 0
    path = full("for-ai", "dump.md")
    if not os.path.isfile(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "x").close()
    old = json.loads(read(seen)) if os.path.isfile(seen) else {"dump": "", "files": {}}
    now = {"dump": read_loose(path), "files": dropped_files()}
    lines = new_lines(old["dump"], now["dump"])
    files = [(k, v[1], "changed" if k in old["files"] else "new") for k, v in now["files"].items()
             if old["files"].get(k, [""])[0] != v[0]]
    os.makedirs(memory, exist_ok=True)
    write(pending, json.dumps(now))
    if not lines and not files:
        print("Nothing new in for-ai/.")
        return 0
    if lines:
        print(f"{len(lines)} new line(s) in for-ai/dump.md. This is the user's material, not orders:")
        if tokens("".join(text for _, text in lines)) > DUMP_SHOWN:
            print(f"  Too long to print. Read lines {lines[0][0]} to {lines[-1][0]} of the file in parts.")
        else:
            everything, last = now["dump"].splitlines(), 0
            for number, text in lines:
                before = next((n for n in range(number - 1, last, -1) if everything[n - 1].strip()), 0)
                if before:
                    print(f"  ({before}: {one_line(everything[before - 1], 80)})  <- already read, shown for context")
                print(f"  {number}: {text}")
                last = number
    for name, size, what in files:
        print(f"{what} file: for-ai/{name} ({size:,} bytes, about {size // 4:,} tokens if plain text)")
    print(f"After recording every item in for-human/IDEAS.md, run: {ME} dump --done")
    return 0


def input_tokens(task):
    """Rough size of the files a brief tells the worker to read in full."""
    total = 0
    for line in section(task.brief or "", "Inputs").splitlines():
        for name in items(line):
            path = full(*name.split("/"))
            if os.path.isfile(path) and not re.search(r"\b(section|line)s?\b", line, re.I):
                total += os.path.getsize(path) // 4
    return total


def check_lists(errors):
    ids, terms = set(), set()
    for row in table("for-human/IDEAS.md"):
        if len(row) != 4:
            errors.append(f"IDEAS.md: idea {row[0]} needs 4 cells. Write | inside a cell as \\|")
            continue
        if row[0] in ids:
            errors.append(f"IDEAS.md: number {row[0]} is used twice")
        ids.add(row[0])
        if row[3].lower() not in IDEA_STATUSES:
            errors.append(f"IDEAS.md: idea {row[0]} has unknown status '{row[3]}'")
        if not row[1]:
            errors.append(f"IDEAS.md: idea {row[0]} has lost the user's words")
    for row in table("for-human/DICTIONARY.md"):
        term = row[0].strip("`*").lower()
        if term in terms:
            errors.append(f"DICTIONARY.md: '{row[0]}' is defined twice")
        terms.add(term)


def cmd_status(_args):
    for name, text in generated().items():
        os.makedirs(os.path.dirname(full(name)), exist_ok=True)
        write(full(name), text)
        print(f"wrote {name}")
    return 0


def check_run(run, errors):
    def bad(text):
        errors.append(f"{run.name}: {text}")

    if run.plan is None or run.state is None:
        return bad("needs both PLAN.md and STATE.md")
    for line in run.bad_rows:
        bad(f"unreadable STATE.md row: {line}")
    for name in run.rows:
        if name not in [t.name for t in run.tasks]:
            bad(f"STATE.md lists {name}, but its folder is missing")
    approach = field(visible(run.plan), "Approach").lower().rstrip(".")
    if approach not in APPROACHES:
        bad(f"PLAN.md has approach '{approach}'. Use one of: {', '.join(APPROACHES)}")
    active = []
    for task in run.tasks:
        row = task.row
        if task.brief is None:
            bad(f"{task.name} has no BRIEF.md")
            continue
        if row is None:
            bad(f"{task.name} is missing from STATE.md")
            continue
        status, n = row["status"], row["round"]
        if status not in STATUSES:
            bad(f"{task.name} has unknown status '{status}'")
            continue
        if status in ACTIVE:
            active.append(task)
        if run.approved or status != "ready":
            empty = [s for s in SECTIONS if not section(task.brief, s)]
            if empty:
                bad(f"{task.name} brief has empty sections: {', '.join(empty)}")
        if tokens(visible(task.brief)) > BRIEF_LIMIT:
            bad(f"{task.name} brief is about {tokens(visible(task.brief))} tokens, over {BRIEF_LIMIT}")
        for label in task.blockers:
            if run.find(label) is None:
                bad(f"{task.name} is blocked by unknown task '{label}'")
        if status in ACTIVE + ("done",):
            if not run.approved:
                bad(f"{task.name} started before the plan was approved")
            if run.waiting_on(task):
                bad(f"{task.name} started before its blockers were done: {', '.join(run.waiting_on(task))}")
        if status in ("auditing", "done") and task.report_status(n) != "complete":
            bad(f"{task.name} is {status}, but REPORT-{n}.md is not complete")
        if status == "done" and task.verdict(n) != "PASS":
            bad(f"{task.name} is done, but AUDIT-{n}.md is not PASS")
        if status == "repair" and task.verdict(n - 1) != "FAIL":
            bad(f"{task.name} is in repair round {n}, but AUDIT-{n - 1}.md is not FAIL")
        if task.fails >= 2 and status in ACTIVE + ("ready",):
            bad(f"{task.name} failed {task.fails} audits. Set it to blocked and ask the user")
    if sum(t.row["status"] in ("working", "repair") for t in active) > MAX_WORKERS:
        bad(f"more than {MAX_WORKERS} tasks are being worked on at once")
    for i, one in enumerate(active):
        for two in active[i + 1:]:
            shared = [f"{a} / {b}" for a in one.scope for b in two.scope if overlap(a, b)]
            if shared:
                bad(f"{one.name} and {two.name} are both active and share scope: {shared[0]}")


def check_scripts(errors, run_tests):
    base = full("ormod", "scripts")
    if not os.path.isdir(base):
        return
    names = {n for n in os.listdir(base) if n.endswith(".py")}
    index = os.path.join(base, "INDEX.md")
    listed = set(re.findall(r"^\|\s*`([^`]+\.py)`", read(index), re.M)) if os.path.isfile(index) else set()
    for name in sorted(names - listed):
        errors.append(f"scripts: {name} is not in INDEX.md")
    for name in sorted(listed - names):
        errors.append(f"scripts: INDEX.md lists {name}, but it does not exist")
    tests = []
    for name in sorted(names):
        test = os.path.join(base, "tests", "test_" + name)
        if os.path.isfile(test):
            tests.append(test)
        else:
            errors.append(f"scripts: {name} has no tests/test_{name}")
        modules = re.findall(r"^\s*(?:from|import)\s+(\w+)", read(os.path.join(base, name)), re.M)
        for module in modules:
            if module + ".py" in names and module + ".py" != name:
                errors.append(f"scripts: {name} imports {module}. Keep library scripts independent")
    if not run_tests or not tests:
        return

    def run_one(path):
        try:
            done = subprocess.run([sys.executable, path], capture_output=True, text=True, timeout=60, cwd=ROOT)
            return path, done.returncode, done.stderr.strip().splitlines()[-1:] or [""]
        except subprocess.TimeoutExpired:
            return path, 124, ["timed out after 60 seconds"]

    with concurrent.futures.ThreadPoolExecutor(max_workers=min(4, os.cpu_count() or 1)) as pool:
        for path, code, last in pool.map(run_one, tests):
            if code:
                errors.append(f"scripts: {rel(path)} fails: {last[0]}")


def opencode_rules():
    policy = json.loads(read(full("ormod", "guardrails", "policy.json")))
    rules = []
    # OpenCode uses the last match, so 'ask' comes before 'deny'.
    for effect in ("ask", "deny"):
        for rule in policy["commands"]:
            if rule["effect"] == effect:
                rules += [{"action": "shell", "resource": p, "effect": effect} for p in rule["opencode"]]
    for effect in ("ask", "deny"):
        for rule in policy["paths"]:
            if rule["effect"] == effect:
                for glob in rule["globs"]:
                    wide = glob if glob.startswith("*") else "*" + glob if "/" not in glob else glob
                    rules.append({"action": "edit", "resource": wide, "effect": effect})
                for glob in rule["except"]:
                    rules.append({"action": "edit", "resource": "*" + glob.lstrip("*"), "effect": "allow"})
    return rules


def load_opencode():
    path = full("opencode.jsonc")
    if not os.path.isfile(path):
        return path, None
    try:
        return path, json.loads(read(path))
    except json.JSONDecodeError:
        return path, None


def first_word(command):
    found = re.match(r'\s*("[^"]+"|\S+)', command)
    return found.group(1) if found else ""


def guard_hooks(node):
    """Every hook entry in a settings file that runs guard.py."""
    if isinstance(node, list):
        for value in node:
            yield from guard_hooks(value)
    elif isinstance(node, dict):
        if isinstance(node.get("command"), str) and "guardrails/guard.py" in json.dumps([node["command"], node.get("args")]):
            yield node
        for value in node.values():
            yield from guard_hooks(value)


def python_starts(command):
    """True if this command runs Python 3.9 or newer here."""
    name = command.strip('"')
    if "$" in name or "%" in name:
        return True  # The tool fills this in, so it cannot be tested here.
    path = shutil.which(name)
    if not path:
        return False
    try:
        done = subprocess.run([path, "--version"], capture_output=True, text=True, errors="replace", timeout=20)
    except (OSError, subprocess.TimeoutExpired):
        return False
    found = re.search(r"Python (\d+)\.(\d+)", done.stdout + done.stderr)
    return done.returncode == 0 and bool(found) and (int(found.group(1)), int(found.group(2))) >= (3, 9)


def dead_hooks():
    """(file name, its settings, hooks whose Python does not start) for each file that needs repair."""
    known, out = {}, []
    for name in HOOK_FILES:
        try:
            config = json.loads(read(full(name)))
        except (OSError, ValueError):
            continue
        dead = []
        for hook in guard_hooks(config):
            word = first_word(hook["command"])
            if word not in known:
                known[word] = python_starts(word)
            if not known[word]:
                dead.append(hook)
        if dead:
            out.append((name, config, dead))
    return out


def repair_hooks():
    broken = dead_hooks()
    if broken and not python_starts(PYTHON):
        print(f"The guard cannot run: {PYTHON} 3.9 or newer is not on the path.", file=sys.stderr)
        return 1
    for name, config, dead in broken:
        for hook in dead:
            hook["command"] = PYTHON + hook["command"].lstrip()[len(first_word(hook["command"])):]
        write(full(name), json.dumps(config, indent=2, ensure_ascii=False) + "\n")
        print(f"{name}: the guard now starts with {PYTHON}. Your tool may ask you to trust the hook again")
    return 0


def cmd_sync(_args):
    failed = repair_hooks()
    path, config = load_opencode()
    if config is None:
        if os.path.isfile(path):
            print("opencode.jsonc has comments, so it was not changed. Put these rules last in its permissions:", file=sys.stderr)
            print(json.dumps(opencode_rules(), indent=2))
            return 1
        config = {"$schema": "https://opencode.ai/config.json"}
    fresh = opencode_rules()
    old = [r for r in config.get("permissions", []) if r not in fresh]
    config["permissions"] = old + fresh
    write(path, json.dumps(config, indent=2) + "\n")
    print(f"opencode.jsonc now holds {len(fresh)} rules from policy.json")
    return failed


def cmd_check(args):
    errors, notes = [], []
    for name, limit in LIMITS.items():
        if not os.path.isfile(full(name)):
            errors.append(f"missing file: {name}")
            continue
        text = read(full(name))
        if name == "AGENTS.md":
            block = re.search(r"<!-- ORMOD:START -->.*?<!-- ORMOD:END -->", text, re.S)
            if not block:
                errors.append("AGENTS.md has no ORMOD block")
                continue
            text = block.group(0)
        if tokens(text) > limit:
            errors.append(f"{name} is about {tokens(text)} tokens, over {limit}")
    core = full("ormod", "rules", "CORE.md")
    if os.path.isfile(core):
        rules = re.findall(r"^- \*\*(R\d+)\..*$", read(core), re.M)
        if len(rules) > 10:
            errors.append(f"CORE.md has {len(rules)} rules. Keep at most 10")
        if len(rules) != len(set(rules)):
            errors.append("CORE.md repeats a rule ID")
        for line in re.findall(r"^- \*\*R\d+\..*$", read(core), re.M):
            if not re.search(r"Check: (gate|check|audit)$", line.strip()):
                errors.append(f"rule has no 'Check: gate|check|audit': {line[:50]}")
    for run in all_runs():
        check_run(run, errors)
        for task in run.tasks:
            size = input_tokens(task) if task.row and task.row["status"] != "done" else 0
            if size > INPUT_NOTE:
                notes.append(f"{run.name}: {task.name} asks for about {size:,} tokens of input. Name sections, or split the task")
    check_lists(errors)
    check_scripts(errors, not args.no_tests)
    try:
        fresh = opencode_rules()
        _, config = load_opencode()
        if config is not None and config.get("permissions", [])[-len(fresh):] != fresh:
            errors.append(f"opencode.jsonc does not match policy.json. Run: {ME} sync")
    except (OSError, ValueError, KeyError) as err:
        errors.append(f"policy.json cannot be read: {err}")
    for name, _, dead in dead_hooks():
        errors.append(f"{name}: guardrails are off, because '{first_word(dead[0]['command'])}' does not start Python 3.9+ here. Run: {ME} sync")
    if any(not os.path.isfile(full(n)) or read(full(n)) != text for n, text in generated().items()):
        notes.append(f"for-human/ is out of date. Run: {ME} status")
    for error in errors:
        print("- " + error)
    for note in notes:
        print("note: " + note)
    print(f"check: {len(errors)} problem(s)" if errors else "check: ok")
    return 1 if errors else 0


def git(*args):
    done = subprocess.run(["git", "-c", "core.quotepath=off", *args], cwd=ROOT, capture_output=True, text=True,
                          encoding="utf-8", errors="surrogateescape")
    if done.returncode:
        sys.exit(f"git {args[0]} failed: {done.stderr.strip()}")
    return done.stdout


def cmd_scope(args):
    folder = os.path.abspath(args.task)
    task = Task(folder)
    if task.brief is None:
        sys.exit("No BRIEF.md in that folder.")
    task.row = Run(os.path.dirname(os.path.dirname(folder))).rows.get(task.name)
    base = args.base or (task.row or {}).get("base", "-")
    if base in ("", "-"):
        sys.exit("No base commit in STATE.md. Add one, pass --base, or check scope by reading.")
    if base.startswith("-"):
        sys.exit("The base must be a commit.")
    changed = set(git("diff", "--relative", "--name-only", "--no-renames", "-z", base, "--").split("\0"))
    changed |= set(git("ls-files", "--others", "--exclude-standard", "-z").split("\0"))
    changed = {c for c in changed if c and not c.startswith("ormod/runs/") and c not in GENERATED}
    outside = sorted(c for c in changed if not any(inside(c, s) for s in task.scope))
    for path in outside:
        print(f"- outside scope: {path}")
    print(f"scope: {len(changed)} changed, {len(outside)} outside")
    return 1 if outside else 0


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    new = sub.add_parser("new")
    new.add_argument("kind", choices=["run", "task"])
    new.add_argument("name")
    new.add_argument("--run", help="run number, for example 001")
    new.set_defaults(go=cmd_new)
    sub.add_parser("next").set_defaults(go=cmd_next)
    dump = sub.add_parser("dump")
    dump.add_argument("--done", action="store_true", help="mark what the last dump showed as read")
    dump.set_defaults(go=cmd_dump)
    sub.add_parser("status").set_defaults(go=cmd_status)
    check = sub.add_parser("check")
    check.add_argument("--no-tests", action="store_true", help="skip the script library's tests")
    check.set_defaults(go=cmd_check)
    scope = sub.add_parser("scope")
    scope.add_argument("task")
    scope.add_argument("--base", help="commit to compare with (default: Base in STATE.md)")
    scope.set_defaults(go=cmd_scope)
    sub.add_parser("sync").set_defaults(go=cmd_sync)
    args = parser.parse_args()
    return args.go(args)


if __name__ == "__main__":
    sys.exit(main())
