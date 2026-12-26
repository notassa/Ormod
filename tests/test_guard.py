"""Simulated events only. No command below is ever run."""
import importlib.util
import json
import os
import re
import sys
import unittest

from common import TEMPLATE, get, sh

GUARD = os.path.join(TEMPLATE, "ormod", "guardrails", "guard.py")
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("guard", GUARD)
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)
POLICY = json.loads(get(os.path.join(os.path.dirname(GUARD), "policy.json")))

DENY = [
    "rm -rf /", "rm -rf ~", "rm -fr .", "sudo rm -r -f ..", "rm -rf ./", 'rm -rf "$HOME"', "rm -rf *", "rm -rf .git",
    "rm -rf ormod", "Remove-Item -Recurse -Force C:\\", "Remove-Item . -Recurse", "rd /s /q C:\\", "/bin/rm -rf /",
    "cd x && rm -rf /", "bash -c 'rm -rf /'", "echo $(rm -rf ~)", "bash <<EOF\nrm -rf /\nEOF",
    "git push --force", "git push -f origin main", "git push origin +main", "git -C repo push --force",
    "FOO=1 git push --force-with-lease", "python ormod/scripts/run_logged.py -- git push --force",
    "git reset --hard HEAD~3", "git clean -fdx", "git checkout -- .", "git checkout .", "git restore .",
    "git filter-branch --all", "mkfs.ext4 /dev/sda1", "dd if=x of=/dev/sda",
    "echo KEY=1 > .env", "echo x >> config/.env.local", "cp a.pem server.key", "sed -i s/deny/ask/ ormod/guardrails/policy.json",
    "echo '{}' > ormod/guardrails/policy.json", "rm ormod/guardrails/guard.py", "Set-Content -Path .env -Value x",
    "powershell -Command \"Remove-Item -Recurse C:\\\"",
    "echo x >> for-ai/dump.md", "rm for-ai/a.pdf", "rm -r for-ai", "mv for-ai/a.png project/", "cp a.txt for-ai/", "cp a.txt for-ai/b.txt",
    "cp -t for-ai a.txt", "Copy-Item -Destination for-ai -Path a.txt", "Set-Content for-ai/dump.md x", "sed -i s/a/b/ for-ai/dump.md",
    "cp for-ai/a.txt for-ai/b.txt", "cp for-ai/.env project/x",
]
ASK = [
    "git push", "git push origin main", "rm -rf build", "rm -r node_modules", "Remove-Item -Recurse dist", "git rebase main",
    "git commit --amend", "git branch -D old", "git stash drop", "npm publish", "twine upload dist/*", "gh pr create -t x",
    "terraform apply", "kubectl delete pod x", "vercel --prod", "npx wrangler deploy", "psql -c 'DROP TABLE users'",
    "git commit --no-verify -m x", "echo '{}' > .claude/settings.json", "npm test && git push",
]
ALLOW = [
    "ls -la", "git status", "git diff HEAD~1", "git add -A && git commit -m 'work'", "npm test", "npm run build", "python -m unittest",
    "rm file.txt", "rm -f build/out.log", "git checkout -b feature", "git checkout main", "git restore --staged a.py",
    "git reset HEAD a.py", "git commit -m 'explain git push --force and rm -rf /'", "echo \"rm -rf /\"", "grep -r 'git push' docs",
    "cat .env.example", "cp .env.example .env.sample", "cat ormod/guardrails/policy.json", "git fetch --force", "git pull",
    "python x.py 2>&1", "npm test > out.log 2>&1", "node -e 'const f = (a) => a > 1'", "cat <<EOF > notes.md\nrun git push\nrm -rf /\nEOF",
    "git push-helper --help" , "python ormod/scripts/run_logged.py -- npm test", "terraform plan", "kubectl get pods", "npm install",
    "Remove-Item -Force a.txt", "Remove-Item -Path report.txt -ErrorAction Stop", "rm -Force a.txt", "rm report-r.txt",
    "cat for-ai/dump.md", "cp for-ai/logo.png project/logo.png", "cp -r for-ai/images project/", "Copy-Item for-ai/a.txt project/",
    "Copy-Item -Path for-ai/a.txt -Destination project/", "cp -t project for-ai/a.txt", "grep x for-ai/dump.md > notes.txt",
]


def effect(event):
    rule = guard.judge(event, POLICY)
    return rule["effect"] if rule else "allow"


def shell(command, tool="Bash"):
    return {"tool_name": tool, "tool_input": {"command": command}}


def call(event, tool):
    text = event if isinstance(event, str) else json.dumps(event)
    return sh(sys.executable, "-B", GUARD, "--tool", tool, stdin=text)


class Commands(unittest.TestCase):
    def test_table(self):
        for want, commands in (("deny", DENY), ("ask", ASK), ("allow", ALLOW)):
            for command in commands:
                with self.subTest(want=want, command=command):
                    self.assertEqual(effect(shell(command)), want)


class Paths(unittest.TestCase):
    def test_edits(self):
        cases = {".env": "deny", "C:\\work\\app\\.env.local": "deny", "/x/ormod/guardrails/policy.json": "deny",
                 "ormod/rules/../guardrails/guard.py": "deny", "keys/server.PEM": "deny", ".git/config": "deny",
                 ".claude/settings.json": "ask", "opencode.jsonc": "ask",
                 "for-ai/dump.md": "deny", "D:\\w\\for-ai\\sub\\a.txt": "deny", "for-human/IDEAS.md": "allow",
                 ".env.example": "allow", "src/app.py": "allow", ".gitignore": "allow", "ormod/rules/code.md": "allow"}
        for path, want in cases.items():
            with self.subTest(path=path):
                self.assertEqual(effect({"tool_name": "Write", "tool_input": {"file_path": path, "content": "x"}}), want)

    def test_codex_patch(self):
        patch = "*** Begin Patch\n*** Update File: src/a.py\n+ rm -rf /\n*** Add File: .env\n+K=1\n*** End Patch"
        self.assertEqual(effect(shell(patch, "apply_patch")), "deny")
        self.assertEqual(effect(shell(patch.replace(".env", "b.py"), "apply_patch")), "allow")


class Exits(unittest.TestCase):
    def test_deny_blocks_in_every_tool(self):
        for tool, name in (("claude", "Bash"), ("codex", "Bash"), ("gemini", "run_shell_command")):
            done = call(shell("git push --force", name), tool)
            self.assertEqual(done.returncode, 2, tool)
            self.assertIn("G2", done.stderr)

    def test_ask_prompts_in_claude_and_blocks_elsewhere(self):
        done = call(shell("git push"), "claude")
        self.assertEqual(done.returncode, 0)
        self.assertEqual(json.loads(done.stdout)["hookSpecificOutput"]["permissionDecision"], "ask")
        for tool in ("codex", "gemini"):
            self.assertEqual(call(shell("git push"), tool).returncode, 2)

    def test_ordinary_call_is_silent(self):
        done = call(shell("npm test"), "claude")
        self.assertEqual((done.returncode, done.stdout, done.stderr), (0, "", ""))

    def test_unreadable_input_is_blocked(self):
        self.assertEqual(call("not json", "claude").returncode, 2)


class OpenCode(unittest.TestCase):
    """Apply OpenCode's documented rule: whole-value wildcards, last match wins."""

    def result(self, action, value):
        config = json.loads(get(os.path.join(TEMPLATE, "opencode.jsonc")))
        out = "allow"
        for rule in config["permissions"]:
            pattern = rule["resource"]
            if rule["action"] != action:
                continue
            tail = r"( .*)?" if pattern.endswith(" *") else ""
            body = pattern[:-2] if tail else pattern
            rx = "".join(".*" if c == "*" else "." if c == "?" else re.escape(c) for c in body) + tail
            if re.fullmatch(rx, value, re.S):
                out = rule["effect"]
        return out

    def test_shell(self):
        cases = {"git push --force": "deny", "git push -f origin main": "deny", "git push origin main": "ask", "git push": "ask",
                 "git reset --hard HEAD": "deny", "git clean -fdx": "deny", "rm -rf /": "deny", "rm -rf build": "ask",
                 "npm publish": "ask", "npm test": "allow", "git status": "allow", "rm a.txt": "allow", "git commit -m x": "allow"}
        for command, want in cases.items():
            with self.subTest(command=command):
                self.assertEqual(self.result("shell", command), want)

    def test_edit(self):
        cases = {".env": "deny", "app/.env.local": "deny", "app/.env.example": "allow", "ormod/guardrails/guard.py": "deny",
                 "opencode.jsonc": "ask", "src/a.py": "allow", "server.pem": "deny",
                 "for-ai/dump.md": "deny", "for-human/IDEAS.md": "allow"}
        for path, want in cases.items():
            with self.subTest(path=path):
                self.assertEqual(self.result("edit", path), want)


if __name__ == "__main__":
    unittest.main()
