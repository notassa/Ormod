import json
import os
import unittest

from common import Project, get, put


class Install(Project):
    install = False

    def snapshot(self):
        return {os.path.join(d, n): get(os.path.join(d, n)) for d, _, names in os.walk(self.root) for n in names}

    def test_empty_project_is_complete_and_passes_check(self):
        self.assertEqual(self.do_install().returncode, 0)
        done = self.ormod("check")
        self.assertEqual(done.returncode, 0, done.stdout)
        for name in (".claude/settings.json", ".codex/hooks.json", ".gemini/settings.json", "opencode.jsonc"):
            json.loads(get(self.path(name)))

    def test_repeat_changes_nothing(self):
        self.do_install()
        before = self.snapshot()
        done = self.do_install()
        self.assertIn("0 added, 0 extended", done.stdout)
        self.assertEqual(before, self.snapshot())

    def test_existing_instructions_are_kept_and_extended_once(self):
        put(self.path("AGENTS.md"), "# Mine\nkeep me")
        put(self.path("CLAUDE.md"), "my claude notes\n")
        self.do_install()
        self.do_install()
        agents, claude = get(self.path("AGENTS.md")), get(self.path("CLAUDE.md"))
        self.assertTrue(agents.startswith("# Mine\nkeep me\n"))
        self.assertEqual(agents.count("<!-- ORMOD:START -->"), 1)
        self.assertTrue(claude.startswith("my claude notes\n"))
        self.assertEqual(claude.count("@AGENTS.md"), 1)

    def test_other_existing_files_are_never_changed(self):
        put(self.path(".claude", "settings.json"), '{"mine": true}')
        put(self.path("ormod", "facts", "PROJECT.md"), "my facts")
        done = self.do_install()
        self.assertEqual(get(self.path(".claude", "settings.json")), '{"mine": true}')
        self.assertEqual(get(self.path("ormod", "facts", "PROJECT.md")), "my facts")
        self.assertIn("kept yours: .claude/settings.json", done.stdout)
        self.assertIn("merge this one by hand", done.stdout)

    def test_empty_folder_gets_project_and_dump(self):
        self.do_install()
        self.assertTrue(os.path.isdir(self.path("project")))
        self.assertEqual(get(self.path("for-ai", "dump.md")), "")

    def test_existing_code_stays_put_and_notes_survive(self):
        put(self.path("src", "app.py"), "1")
        put(self.path("for-ai", "dump.md"), "my idea\n")
        self.do_install()
        self.assertFalse(os.path.exists(self.path("project")))
        self.assertEqual(get(self.path("for-ai", "dump.md")), "my idea\n")

    def test_hooks_for_another_system_are_found_and_repaired(self):
        self.do_install()
        names = (".claude/settings.json", ".codex/hooks.json", ".gemini/settings.json")
        good = {name: json.loads(get(self.path(name))) for name in names}
        python = "python" if os.name == "nt" else "python3"
        for name in names:
            text = get(self.path(name)).replace(f'"{python} ', '"no-such-python ').replace(f'"{python}"', '"no-such-python"')
            config = json.loads(text)
            config["hooks"]["Other"] = [{"hooks": [{"type": "command", "command": "no-such-python mine.py é"}]}]
            put(self.path(name), json.dumps(config))
        done = self.ormod("check", "--no-tests")
        self.assertEqual(done.returncode, 1)
        self.assertEqual(done.stdout.count("guardrails are off"), 3, done.stdout)
        self.assertEqual(self.ormod("sync").returncode, 0)
        self.assertEqual(self.ormod("check", "--no-tests").returncode, 0)
        for name in names:
            config = json.loads(get(self.path(name)))
            self.assertEqual(config["hooks"].pop("Other")[0]["hooks"][0]["command"], "no-such-python mine.py é")
            self.assertEqual(config, good[name])

    def test_sync_leaves_working_hooks_alone(self):
        self.do_install()
        before = self.snapshot()
        self.assertEqual(self.ormod("sync").returncode, 0)
        self.assertEqual(before, self.snapshot())

    def test_dry_run_writes_nothing(self):
        done = self.do_install("--dry-run")
        self.assertIn("Dry run", done.stdout)
        self.assertEqual(os.listdir(self.root), [])


if __name__ == "__main__":
    unittest.main()
