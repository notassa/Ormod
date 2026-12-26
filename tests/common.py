import os
import subprocess
import sys
import tempfile
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE = os.path.join(REPO, "template")


def sh(*args, cwd=None, stdin=None):
    return subprocess.run([str(a) for a in args], cwd=cwd, input=stdin, capture_output=True, text=True, encoding="utf-8")


def put(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def get(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


class Project(unittest.TestCase):
    """A temporary project with ORMOD installed."""

    install = True

    def setUp(self):
        self._temp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(self._temp.cleanup)
        self.root = os.path.realpath(self._temp.name)
        if self.install:
            done = self.do_install()
            self.assertEqual(done.returncode, 0, done.stderr)

    def do_install(self, *options):
        return sh(sys.executable, os.path.join(REPO, "install.py"), self.root, *options)

    def path(self, *parts):
        return os.path.join(self.root, *parts)

    def ormod(self, *args):
        return sh(sys.executable, self.path("ormod", "bin", "ormod.py"), *args, cwd=self.root)
