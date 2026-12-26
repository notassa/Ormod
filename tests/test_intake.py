import os
import unittest

from common import Project, put

IDEAS = "| # | Your words | Understood as | Status |\n|---|---|---|---|\n"
TERMS = "| Term | Meaning | Do not confuse with |\n|---|---|---|\n"


class Dump(Project):
    def write(self, text):
        put(self.path("for-ai", "dump.md"), text)

    def shown(self):
        done = self.ormod("dump")
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout

    def test_only_new_lines_appear_and_nothing_is_lost(self):
        self.write("login should be easier\n")
        self.assertIn("1: login should be easier", self.shown())
        self.assertIn("1: login should be easier", self.shown())  # not marked yet, so it stays
        self.write("login should be easier\ndark mode\n")  # added after it was shown
        self.assertEqual(self.ormod("dump", "--done").returncode, 0)
        out = self.shown()
        self.assertIn("2: dark mode", out)
        self.assertIn("(1: login should be easier)", out)
        self.assertIn("1 new line(s)", out)
        self.ormod("dump", "--done")
        self.assertIn("Nothing new", self.shown())

    def test_edits_moves_and_deletions(self):
        self.write("one\ntwo\nthree\n")
        self.shown()
        self.ormod("dump", "--done")
        self.write("three\n\none\n")
        self.assertIn("Nothing new", self.shown())
        self.write("three\none!\nthree\n")
        out = self.shown()
        self.assertIn("2 new line(s)", out)
        self.assertIn("2: one!", out)

    def test_other_encodings_and_languages(self):
        path = self.path("for-ai", "dump.md")
        for text, code in (("saya mahu log masuk mudah \u2713 \u65e5\u672c", "utf-8"), ("id\u00e9e", "utf-16"), ("caf\u00e9", "cp1252")):
            with open(path, "wb") as f:
                f.write(text.encode(code))
            self.assertIn(text, self.shown())

    def test_files_are_listed_not_printed(self):
        put(self.path("for-ai", "sub", "spec.txt"), "do not print me")
        out = self.shown()
        self.assertIn("new file: for-ai/sub/spec.txt", out)
        self.assertNotIn("do not print me", out)
        self.ormod("dump", "--done")
        self.assertIn("Nothing new", self.shown())
        put(self.path("for-ai", "sub", "spec.txt"), "v2")
        self.assertIn("changed file: for-ai/sub/spec.txt", self.shown())

    def test_long_additions_are_not_printed(self):
        self.write("\n".join(f"idea number {n} with some words" for n in range(3000)))
        out = self.shown()
        self.assertIn("Read lines 1 to 3000", out)
        self.assertLess(len(out), 1000)

    def test_done_needs_a_dump_first_and_a_missing_file_is_made(self):
        self.assertEqual(self.ormod("dump", "--done").returncode, 1)
        os.remove(self.path("for-ai", "dump.md"))
        self.assertIn("Nothing new", self.shown())
        self.assertTrue(os.path.isfile(self.path("for-ai", "dump.md")))


class Lists(Project):
    def finds(self, name, text, message):
        put(self.path("for-human", name), text)
        done = self.ormod("check", "--no-tests")
        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertIn(message, done.stdout)

    def test_ideas(self):
        self.finds("IDEAS.md", IDEAS + "| 1 | a | b | someday |\n", "unknown status 'someday'")
        self.finds("IDEAS.md", IDEAS + "| 1 | a | b | done |\n| 1 | c | d | parked |\n", "number 1 is used twice")
        self.finds("IDEAS.md", IDEAS + "| 1 | a | b | c | done |\n", "needs 4 cells")
        self.finds("IDEAS.md", IDEAS + "| 1 | | b | done |\n", "lost the user's words")
        put(self.path("for-human", "IDEAS.md"), IDEAS + "| 1 | a \\| b | c | Parked |\n")
        self.assertEqual(self.ormod("check", "--no-tests").returncode, 0)

    def test_dictionary(self):
        self.finds("DICTIONARY.md", TERMS + "| Run | x | |\n| `run` | y | |\n", "defined twice")

    def test_heavy_input_is_a_note_not_an_error(self):
        self.ormod("new", "run", "Demo")
        self.ormod("new", "task", "one")
        put(self.path("big.txt"), "x" * 100000)
        brief = self.path("ormod", "runs", "001-demo", "tasks", "01-one", "BRIEF.md")
        put(brief, "## Inputs\n- `big.txt`\n")
        done = self.ormod("check", "--no-tests")
        self.assertIn("asks for about 25,000 tokens", done.stdout)
        self.assertEqual(done.returncode, 0, done.stdout)
        put(brief, "## Inputs\n- `big.txt`, section Login\n")
        self.assertNotIn("asks for about", self.ormod("check", "--no-tests").stdout)


if __name__ == "__main__":
    unittest.main()
