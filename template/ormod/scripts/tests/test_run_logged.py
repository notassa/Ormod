import os
import subprocess
import sys
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "run_logged.py")


def run(code, *options):
    with tempfile.TemporaryDirectory() as folder:
        log = os.path.join(folder, "out.log")
        done = subprocess.run([sys.executable, SCRIPT, "--log", log, *options, "--", sys.executable, "-c", code],
                              capture_output=True, text=True)
        with open(log, encoding="utf-8") as f:
            return done, f.read()


class RunLogged(unittest.TestCase):
    def test_success_is_short_and_log_is_complete(self):
        done, log = run("for i in range(500): print('line', i)")
        self.assertEqual(done.returncode, 0)
        self.assertLess(len(done.stdout.splitlines()), 12)
        self.assertEqual(len(log.splitlines()), 500)

    def test_failure_keeps_exit_code_and_shows_early_error(self):
        done, _ = run("print('ERROR: early'); [print(i) for i in range(50)]; raise SystemExit(3)")
        self.assertEqual(done.returncode, 3)
        self.assertIn("ERROR: early", done.stdout)

    def test_timeout_is_reported(self):
        done, _ = run("import time; time.sleep(30)", "--timeout", "0.5")
        self.assertEqual(done.returncode, 124)


if __name__ == "__main__":
    unittest.main()
