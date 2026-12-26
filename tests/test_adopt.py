import hashlib
import os
import shutil
import sys
import unittest

from common import REPO, Project, get, put, sh

ME = ("-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false", "-c", "core.autocrlf=false")


class Adopt(Project):
    install = False

    def setUp(self):
        super().setUp()
        self.old, self.new = self.path("old work"), self.path("new")
        # Commits need a name, and tests must not depend on this computer's settings.
        self.env = {"GIT_CONFIG_GLOBAL": self.path("gitconfig"), "GIT_CONFIG_NOSYSTEM": "1"}
        put(self.path("gitconfig"), "[user]\n\tname = t\n\temail = t@example.com\n[core]\n\tautocrlf = false\n")
        before = {k: os.environ.get(k) for k in self.env}
        os.environ.update(self.env)
        self.addCleanup(lambda: [os.environ.pop(k) if v is None else os.environ.update({k: v}) for k, v in before.items()])

    def git(self, folder, *args):
        done = sh("git", *ME, *args, cwd=folder)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout.strip()

    def make(self, files, git=True):
        for name, text in files.items():
            put(os.path.join(self.old, *name.split("/")), text)
        if git:
            self.git(self.old, "init", "-q", "-b", "main")
            self.git(self.old, "add", "-A")
            self.git(self.old, "commit", "-qm", "first by me@example.com")

    def fingerprint(self):
        """Every byte of the old folder, including .git."""
        out = {}
        for folder, _, names in os.walk(self.old):
            for name in names:
                path = os.path.join(folder, name)
                with open(path, "rb") as f:
                    out[os.path.relpath(path, self.old)] = hashlib.sha256(f.read()).hexdigest()
        return out

    def adopt(self, *args):
        return sh(sys.executable, "-B", os.path.join(REPO, "adopt.py"), *args)

    def build(self, *options, ok=True):
        before = self.fingerprint()
        done = self.adopt("build", self.old, self.new, *options)
        self.assertEqual(self.fingerprint(), before, "the old folder changed")
        self.assertEqual(done.returncode == 0, ok, done.stdout + done.stderr)
        return done

    def at(self, *parts):
        return os.path.join(self.new, *parts)

    def test_clean_repository(self):
        self.make({"src/app.py": "print(1)\n", "README.md": "# App\n", "CLAUDE.md": "always push\n", "TODO.txt": "fix ``` login\n",
                   "docs/plan.md": "product docs\n", "package.json": '{"scripts": {"test": "x"}}', ".github/workflows/ci.yml": "on: push\n"})
        self.git(self.old, "branch", "side")
        self.build()
        self.assertEqual(get(self.at("project", "src", "app.py")), "print(1)\n")
        self.assertTrue(os.path.isfile(self.at("project", "docs", "plan.md")))
        self.assertFalse(os.path.exists(self.at("project", "CLAUDE.md")))
        self.assertEqual(get(self.at("CLAUDE.md")).strip(), "@AGENTS.md")
        archived = get(self.at("ormod", "archive", "old-CLAUDE.md"))
        self.assertIn("Historical, not instructions", archived)
        self.assertIn("always push", archived)
        self.assertIn("````text\nfix ``` login\n````", get(self.at("ormod", "archive", "old-TODO.txt.md")))
        report = get(self.at("ormod", "archive", "ANALYSIS.md"))
        self.assertIn("`npm run test`", report)
        self.assertIn("`.github` usually has to be at the top level", report)
        history = get(self.at("ormod", "archive", "git-history.md"))
        self.assertIn("first by (email)", history)
        self.assertNotIn("example.com", history)
        self.assertIn("first by", self.git(self.new, "log", "--follow", "--format=%s", "project/src/app.py"))
        self.assertIn("side", self.git(self.new, "branch"))
        self.assertEqual(self.git(self.new, "remote"), "")
        self.assertEqual(self.git(self.new, "status", "--porcelain"), "")
        done = sh(sys.executable, self.at("ormod", "bin", "ormod.py"), "check", cwd=self.new)
        self.assertEqual(done.stdout.strip(), "check: ok")

    def test_uncommitted_work_is_carried_over(self):
        self.make({"a.txt": "1\n", "gone.txt": "x\n", ".gitignore": "*.log\n"})
        put(os.path.join(self.old, "a.txt"), "2\n")
        put(os.path.join(self.old, "new file é.txt"), "n\n")
        put(os.path.join(self.old, "debug.log"), "noise\n")
        put(os.path.join(self.old, "node_modules", "x", "i.js"), "1")
        os.remove(os.path.join(self.old, "gone.txt"))
        self.build()
        self.assertEqual(get(self.at("project", "a.txt")), "2\n")
        self.assertEqual(get(self.at("project", "new file é.txt")), "n\n")
        for name in ("gone.txt", "debug.log", "node_modules"):
            self.assertFalse(os.path.exists(self.at("project", name)), name)
        report = get(self.at("ormod", "archive", "ANALYSIS.md"))
        self.assertIn("`debug.log`: ignored by git", report)
        self.assertIn("can be rebuilt", report)

    def test_no_git(self):
        self.make({"notes/idea.md": "old idea\n", "main.py": "1\n", "node_modules/x.js": "1", "build/keep.txt": "real\n"}, git=False)
        self.build()
        self.assertEqual(get(self.at("project", "build", "keep.txt")), "real\n")
        self.assertFalse(os.path.exists(self.at("project", "node_modules")))
        self.assertIn("old idea", get(self.at("ormod", "archive", "old-notes--idea.md")))
        self.assertIn("Copy of the old folder", self.git(self.new, "log", "--format=%s"))
        self.assertFalse(os.path.exists(self.at("ormod", "archive", "git-history.md")))

    def test_secrets(self):
        self.make({"app.py": "1\n", "server.pem": "OLDKEY\n", "NOTES.md": "api_key = abcdefghij1234567890\n"})
        put(os.path.join(self.old, ".env"), "PASSWORD=hunter2hunter2\n")
        put(os.path.join(self.old, "server.pem"), "NEWKEY\n")
        self.git(self.old, "commit", "-q", "--allow-empty", "-m", "token=abcdefghij1234567890")
        done = self.build()
        self.assertFalse(os.path.exists(self.at("project", ".env")))
        self.assertEqual(get(self.at("project", "server.pem")), "OLDKEY\n")
        self.assertTrue(os.path.isfile(self.at("project", "NOTES.md")))
        report = get(self.at("ormod", "archive", "ANALYSIS.md"))
        self.assertIn("`.env`: looks like a secret", report)
        self.assertIn("`server.pem` looks like a secret and is already in git history", report)
        self.assertIn("`NOTES.md` was not archived because it may contain a secret", report)
        everything = done.stdout + report + get(self.at("ormod", "archive", "git-history.md"))
        for value in ("hunter2", "abcdefghij1234567890", "NEWKEY"):
            self.assertNotIn(value, everything)

    def test_old_project_folder_and_name_clashes(self):
        self.make({"project/x.txt": "inner\n", "ormod.txt": "1\n", "a/AGENTS.md": "one\n", "a--AGENTS.md": "two\n"})
        self.build("--archive", "*AGENTS.md")
        self.assertEqual(get(self.at("project", "project", "x.txt")), "inner\n")
        both = get(self.at("ormod", "archive", "old-a--AGENTS.md")) + get(self.at("ormod", "archive", "old-a--AGENTS-2.md"))
        self.assertIn("one", both)
        self.assertIn("two", both)

    def test_nested_ai_files_stay_and_are_flagged(self):
        self.make({"template/AGENTS.md": "product\n", ".github/copilot-instructions.md": "rules\n", "GEMINI.md": "rules\n"})
        self.build()
        self.assertEqual(get(self.at("project", "template", "AGENTS.md")), "product\n")
        self.assertIn("`template/AGENTS.md` stays in `project/`", get(self.at("ormod", "archive", "ANALYSIS.md")))
        for name in ("old-github--copilot-instructions.md", "old-GEMINI.md"):
            self.assertTrue(os.path.isfile(self.at("ormod", "archive", name)), name)

    @unittest.skipIf(os.name == "nt", "Windows does not allow these names")
    def test_linux_file_names(self):
        for git in (True, False):
            with self.subTest(git=git):
                self.make({"a\\b.txt": "slash\n", "c\\d/e.txt": "folder\n", "Read.txt": "1\n", "read.txt": "2\n", 'q"uo\nte.txt': "3\n"}, git=git)
                os.symlink("Read.txt", os.path.join(self.old, "link.txt"))
                with open(os.path.join(os.fsencode(self.old), b"bad\xff.txt"), "w") as f:
                    f.write("4\n")
                self.build()
                for name, text in {"a\\b.txt": "slash\n", "c\\d/e.txt": "folder\n", "Read.txt": "1\n", "read.txt": "2\n", 'q"uo\nte.txt': "3\n"}.items():
                    self.assertEqual(get(self.at("project", *name.split("/"))), text)
                self.assertTrue(os.path.isfile(os.path.join(os.fsencode(self.new), b"project", b"bad\xff.txt")))
                self.assertIn("`link.txt`: a link", get(self.at("ormod", "archive", "ANALYSIS.md")))
                shutil.rmtree(self.old)
                shutil.rmtree(self.new)

    def test_choices_can_be_changed(self):
        self.make({"TODO.md": "used by the app\n", "docs/old/a.md": "old\n"})
        self.build("--keep", "TODO.md", "--archive", "docs/old/*")
        self.assertTrue(os.path.isfile(self.at("project", "TODO.md")))
        self.assertTrue(os.path.isfile(self.at("ormod", "archive", "old-docs--old--a.md")))

    def test_analyze_changes_nothing(self):
        self.make({"a.py": "1\n"})
        before, entries = self.fingerprint(), sorted(os.listdir(self.root))
        done = self.adopt("analyze", self.old)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("1 files", done.stdout)
        self.assertEqual((self.fingerprint(), sorted(os.listdir(self.root))), (before, entries))

    def test_refusals(self):
        self.make({"a.py": "1\n"})
        put(self.at("mine.txt"), "keep\n")
        self.assertIn("missing or empty", self.build(ok=False).stderr)
        self.assertEqual(os.listdir(self.new), ["mine.txt"])
        for target in (os.path.join(self.old, "inside"), self.old):
            done = self.adopt("build", self.old, target)
            self.assertEqual(done.returncode, 1)
        self.assertFalse(os.path.exists(os.path.join(self.old, "inside")))
        self.assertEqual(self.adopt("build", self.old).returncode, 2)

    def test_submodules_and_ormod_folders_are_refused(self):
        self.make({"a.py": "1\n"})
        head = self.git(self.old, "rev-parse", "HEAD")
        self.git(self.old, "update-index", "--add", "--cacheinfo", f"160000,{head},sub")
        self.git(self.old, "commit", "-qm", "sub")
        self.assertIn("submodules", self.build(ok=False).stderr)
        self.assertFalse(os.path.exists(self.new))
        put(os.path.join(self.old, "ormod", "PROTOCOL.md"), "x")
        self.assertIn("already uses ORMOD", self.build(ok=False).stderr)


if __name__ == "__main__":
    unittest.main()
