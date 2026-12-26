import os
import unittest

from common import Project, get, put, sh

BRIEF = """# Brief

## Goal
Do it.

## Original request
Idea 1: "make it work"

## Inputs
- none

## Scope
- `{scope}`

## Done when
- It works.

## Proof
`python -c pass`

## Blocked by
{blocked}

## Risk
low
"""
RUN = "ormod/runs/001-demo"


class Check(Project):
    def setUp(self):
        super().setUp()
        self.ormod("new", "run", "Demo")
        self.edit(f"{RUN}/PLAN.md", "**Approved:** no", "**Approved:** yes, 2026-12-26")

    def edit(self, name, old, new):
        text = get(self.path(name))
        self.assertIn(old, text)
        put(self.path(name), text.replace(old, new, 1))

    def task(self, name, status="ready", number=1, scope="src/a.py", blocked="none", base="-"):
        self.ormod("new", "task", name)
        folder = sorted(os.listdir(self.path(RUN, "tasks")))[-1]
        put(self.path(RUN, "tasks", folder, "BRIEF.md"), BRIEF.format(scope=scope, blocked=blocked))
        self.edit(f"{RUN}/STATE.md", f"| {folder} | ready | 1 | - | - |", f"| {folder} | {status} | {number} | - | {base} |")
        return f"{RUN}/tasks/{folder}"

    def report(self, folder, number=1, status="complete"):
        put(self.path(folder, f"REPORT-{number}.md"), f"# Report\n\n**Status:** {status}\n")

    def audit(self, folder, verdict, number=1):
        put(self.path(folder, f"AUDIT-{number}.md"), f"# Audit\n\n**Verdict:** {verdict}\n")

    def finds(self, text):
        done = self.ormod("check", "--no-tests")
        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertIn(text, done.stdout)

    def clean(self):
        done = self.ormod("check", "--no-tests")
        self.assertEqual(done.returncode, 0, done.stdout)

    def test_full_lifecycle_is_clean_and_next_points_the_way(self):
        folder = self.task("one")
        self.clean()
        self.assertIn(f"Read ormod/roles/worker.md, then do {folder}/BRIEF.md", self.ormod("next").stdout)
        self.edit(f"{RUN}/STATE.md", "| ready |", "| working |")
        self.assertIn("a fresh one continues this round", self.ormod("next").stdout)
        self.report(folder)
        self.assertIn(f"Read ormod/roles/auditor.md, then audit {folder}/BRIEF.md", self.ormod("next").stdout)
        self.edit(f"{RUN}/STATE.md", "| working |", "| auditing |")
        self.audit(folder, "PASS")
        self.assertIn("audit says PASS", self.ormod("next").stdout)
        self.edit(f"{RUN}/STATE.md", "| auditing |", "| done |")
        self.clean()
        self.assertIn("No unfinished run", self.ormod("next").stdout)

    def test_done_needs_a_passing_audit(self):
        folder = self.task("one", "done")
        self.report(folder)
        self.finds("AUDIT-1.md is not PASS")

    def test_audit_needs_a_complete_report(self):
        self.report(self.task("one", "auditing"), status="in progress")
        self.finds("REPORT-1.md is not complete")

    def test_two_failed_audits_must_stop(self):
        folder = self.task("one", "repair", 3)
        for n in (1, 2):
            self.report(folder, n)
            self.audit(folder, "FAIL", n)
        self.finds("Set it to blocked and ask the user")

    def test_work_before_approval(self):
        self.edit(f"{RUN}/PLAN.md", "**Approved:** yes", "**Approved:** no")
        self.task("one", "working")
        self.finds("started before the plan was approved")

    def test_work_before_blocker_is_done(self):
        self.task("one", "ready")
        self.task("two", "working", scope="src/b.py", blocked="- 01")
        self.finds("started before its blockers were done")

    def test_unknown_blocker_and_status(self):
        self.task("one", "finished")
        self.finds("unknown status 'finished'")
        self.task("two", blocked="- 09")
        self.finds("unknown task '09'")

    def test_overlapping_scope(self):
        self.task("one", "working", scope="src/**")
        self.task("two", "working", scope="src/b.py")
        self.finds("share scope")

    def test_separate_scope_is_fine(self):
        self.task("one", "working", scope="src/**")
        self.task("two", "working", scope="docs/**")
        self.clean()

    def test_approach_must_be_known(self):
        for value in ("prototype first", "Staged"):
            self.edit(f"{RUN}/PLAN.md", "**Approach:** direct", f"**Approach:** {value}")
            self.clean()
            self.edit(f"{RUN}/PLAN.md", f"**Approach:** {value}", "**Approach:** direct")
        self.edit(f"{RUN}/PLAN.md", "**Approach:** direct", "**Approach:** waterfall")
        self.finds("approach 'waterfall'")

    def test_original_request_is_required(self):
        folder = self.task("one")
        self.edit(f"{folder}/BRIEF.md", 'Idea 1: "make it work"', "")
        self.finds("empty sections: Original request")

    def test_too_many_workers(self):
        for n in range(4):
            self.task(f"t{n}", "working", scope=f"src/{n}.py")
        self.finds("more than 3 tasks")

    def test_empty_section_missing_brief_and_missing_row(self):
        folder = self.task("one")
        self.edit(f"{folder}/BRIEF.md", "- It works.", "<!-- later -->")
        self.finds("empty sections: Done when")
        os.remove(self.path(folder, "BRIEF.md"))
        self.finds("has no BRIEF.md")
        os.makedirs(self.path(RUN, "tasks", "07-lost"))
        put(self.path(RUN, "tasks", "07-lost", "BRIEF.md"), BRIEF.format(scope="x", blocked="none"))
        self.finds("07-lost is missing from STATE.md")

    def test_size_limits(self):
        put(self.path("ormod/roles/worker.md"), "x" * 4000)
        self.finds("ormod/roles/worker.md is about 1000 tokens")

    def test_script_library(self):
        put(self.path("ormod/scripts/lonely.py"), "print(1)\n")
        self.finds("lonely.py is not in INDEX.md")
        self.finds("lonely.py has no tests/test_lonely.py")
        put(self.path("ormod/scripts/tests/test_lonely.py"), "raise SystemExit('broken')\n")
        done = self.ormod("check")
        self.assertIn("test_lonely.py fails: broken", done.stdout)

    def test_policy_drift(self):
        self.edit("ormod/guardrails/policy.json", '"git push -f*"', '"git push -f *"')
        self.finds("opencode.jsonc does not match")
        self.assertEqual(self.ormod("sync").returncode, 0)
        self.clean()

    def test_status_is_repeatable_and_current(self):
        names = [self.path("for-human", n) for n in ("PROGRESS.md", "HISTORY.md")]
        self.edit(f"{RUN}/PLAN.md", "**Approved:** yes, 2026-12-26", "**Approved:** no")
        folder = self.task("one")
        self.assertIn("note: for-human/ is out of date", self.ormod("check", "--no-tests").stdout)
        self.ormod("status")
        self.assertIn("Approve or change the plan", get(names[0]))
        self.assertNotIn("note:", self.ormod("check", "--no-tests").stdout)
        self.edit(f"{RUN}/PLAN.md", "**Approved:** no", "**Approved:** yes")
        self.edit(f"{RUN}/STATE.md", "| ready |", "| done |")
        self.report(folder)
        self.audit(folder, "PASS\n\n**Date:** 2026-12-27")
        self.ormod("status")
        first = [get(n) for n in names]
        self.assertIn("No unfinished run", first[0])
        self.assertIn("| 01-one | Do it. | 1 | 2026-12-27 |", first[1])
        self.ormod("status")
        self.assertEqual(first, [get(n) for n in names])

    def test_blocked_task_and_open_question_reach_the_user(self):
        self.task("one", "blocked")
        self.edit(f"{RUN}/STATE.md", "| - | - | |", "| - | - | which login? |")
        put(self.path("for-human/IDEAS.md"), "| # | Your words | Understood as | Status |\n|---|---|---|---|\n| 1 | a \\| b | Dark mode? | question |\n")
        self.ormod("status")
        text = get(self.path("for-human/PROGRESS.md"))
        self.assertIn("01-one is blocked: which login?", text)
        self.assertIn("Idea 1: Dark mode?", text)

    def test_scope_with_git(self):
        def git(*a):
            done = sh("git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", *a, cwd=self.root)
            self.assertEqual(done.returncode, 0, done.stderr)
            return done.stdout.strip()
        git("init", "-q")
        git("add", "-A")
        git("commit", "-qm", "base")
        folder = self.task("one", "working", scope="src/**", base=git("rev-parse", "HEAD"))
        put(self.path("src/ok.py"), "1")
        self.ormod("status")
        self.assertIn("working", get(self.path("for-human/PROGRESS.md")))
        done = self.ormod("scope", folder)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        put(self.path("docs/my notes é.md"), "1")
        done = self.ormod("scope", folder)
        self.assertEqual(done.returncode, 1)
        self.assertIn("outside scope: docs/my notes é.md", done.stdout)
        self.assertNotIn("for-human", done.stdout)
        git("add", "-A")
        git("commit", "-qm", "work")
        self.assertEqual(self.ormod("scope", folder).returncode, 1)


if __name__ == "__main__":
    unittest.main()
