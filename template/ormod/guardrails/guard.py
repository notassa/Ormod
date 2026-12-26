#!/usr/bin/env python3
"""Block unsafe tool calls before they run.

Claude Code, Codex and Gemini CLI send each pending call as JSON on stdin.
Exit 0 allows it. Exit 2 blocks it and sends the reason to the agent.
The policy is policy.json. This catches mistakes. It is not a sandbox.
"""
import argparse
import fnmatch
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SHELLS = re.compile(r"^(?:\S*[/\\])?(?:bash|sh|zsh|dash|pwsh|powershell|cmd)(?:\.exe)?\b", re.I)
WRITERS = re.compile(
    r"^(rm|mv|cp|tee|sed\b.*\s-i|perl\b.*\s-[a-z]*i|truncate|touch|chmod|dd|install|ln|del|erase|move|copy|ren"
    r"|Set-Content|Add-Content|Out-File|New-Item|Remove-Item|Move-Item|Copy-Item|Clear-Content|Rename-Item"
    r"|git (checkout|restore|rm|mv))\b", re.I)
COPIERS = re.compile(r"^(cp|copy|Copy-Item)\b", re.I)
MAX_DEPTH = 5


def strip_heredocs(text):
    """Drop heredoc bodies, which are data, unless a shell will run them."""
    out, lines, i = [], text.split("\n"), 0
    while i < len(lines):
        line = lines[i]
        out.append(line)
        found = re.search(r"<<-?\s*(['\"]?)(\w+)\1", line)
        i += 1
        if found:
            keep = bool(SHELLS.match(line.strip()))
            while i < len(lines) and lines[i].strip() != found.group(2):
                if keep:
                    out.append(lines[i])
                i += 1
            i += 1
    return "\n".join(out)


def split_commands(text):
    """Split on ; & | and newlines, but not inside quotes."""
    parts, buf, quote, i = [], [], None, 0
    while i < len(text):
        ch = text[i]
        if quote:
            buf.append(ch)
            if ch == "\\" and quote == '"' and i + 1 < len(text):
                buf.append(text[i + 1])
                i += 1
            elif ch == quote:
                quote = None
        elif ch in "'\"":
            quote = ch
            buf.append(ch)
        elif ch == "\\" and text[i + 1:i + 2] == "\n":
            i += 1
        elif ch in ";|\n" or (ch == "&" and (not buf or buf[-1] != ">") and text[i + 1:i + 2] != ">"):
            parts.append("".join(buf))
            buf = []
        else:
            buf.append(ch)
        i += 1
    parts.append("".join(buf))
    return [p.strip() for p in parts if p.strip()]


def normalise(cmd):
    """Remove wrappers so that rules can match from the first word."""
    cmd = re.sub(r"\s+", " ", cmd).strip().lstrip("({ ").strip()
    while True:
        new = re.sub(r"^(sudo( -\w+)*|env|nohup|time|command|exec|then|do|else|xargs( -\S+)*|&) ", "", cmd)
        new = re.sub(r"^[A-Za-z_]\w*=(\"[^\"]*\"|'[^']*'|\S*) ", "", new)
        if new == cmd:
            break
        cmd = new
    cmd = re.sub(r"^(?:\"([^\"]+)\"|(\S+))", lambda m: re.sub(r"^.*[/\\](?=.)", "", (m.group(1) or m.group(2))), cmd, count=1)
    cmd = re.sub(r"^([\w-]+)\.exe\b", r"\1", cmd, flags=re.I)
    if re.match(r"git\b", cmd):
        option = r"^git (?:-[Cc] (?:\"[^\"]*\"|'[^']*'|\S+)|--(?:git-dir|work-tree)[= ]\S+|--no-pager|-P) "
        while re.match(option, cmd):
            cmd = re.sub(option, "git ", cmd, count=1)
    return cmd


def nested(cmd):
    """Find commands carried inside another command."""
    found = [m.group(1) or m.group(2) for m in re.finditer(r"\$\(([^()]*)\)|`([^`]*)`", cmd)]
    if SHELLS.match(cmd):
        inner = re.search(r"\s(?:-\w*c|-Command|/c)\s+(.*)$", cmd, re.I)
        if inner:
            found.append(inner.group(1).strip().strip("'\""))
    wrapped = re.search(r"run_logged\.py\b.*?\s--\s+(.*)$", cmd)
    if wrapped:
        found.append(wrapped.group(1))
    return [f for f in found if f]


def expand(text, depth=0):
    for part in split_commands(strip_heredocs(text)):
        cmd = normalise(part)
        yield cmd
        if depth < MAX_DEPTH:
            for inner in nested(cmd):
                yield from expand(inner, depth + 1)


def path_rule(path, policy):
    clean = path.strip().strip("'\"").replace("\\", "/")
    clean = re.sub(r"/+", "/", os.path.normpath(clean).replace("\\", "/")).lower()
    name = clean.rsplit("/", 1)[-1]

    def hit(glob):
        glob = glob.lower()
        if "/" in glob:
            return fnmatch.fnmatchcase(clean, glob) or fnmatch.fnmatchcase(clean, "*/" + glob)
        return fnmatch.fnmatchcase(name, glob)

    for rule in policy["paths"]:
        if any(hit(g) for g in rule["globs"]) and not any(hit(g) for g in rule["except"]):
            return rule
    return None


def written_paths(cmd):
    """Paths a shell command may write: redirect targets, and arguments of writing commands."""
    unquoted = re.sub(r"\"[^\"]*\"|'[^']*'", lambda m: m.group(0).replace(">", " "), cmd)
    for m in re.finditer(r"(?<![0-9&=-])[0-9]?>>?\s*(\"[^\"]+\"|'[^']+'|[^\s<>&]+)", unquoted):
        yield m.group(1)
    if WRITERS.match(cmd):
        yield from re.findall(r"\"[^\"]+\"|'[^']+'|[^\s<>]+", cmd)[1:]


def copy_target(cmd):
    """Where a copy command writes."""
    words = [w.strip("'\"") for w in re.findall(r"\"[^\"]+\"|'[^']+'|[^\s<>]+", cmd)[1:]]
    for i, word in enumerate(words):
        named = re.match(r"--target-directory=(.+)", word)
        if named:
            return named.group(1)
        if re.fullmatch(r"-t|--target-directory|-dest\w*", word, re.I) and i + 1 < len(words):
            return words[i + 1]
    plain = [w for w in words if not w.startswith("-")]
    return plain[-1] if plain else ""


def command_paths(cmd, policy):
    """Path rules a command breaks. A 'copy_out' rule allows copying from the path, not into it."""
    for path in written_paths(cmd):
        rule = path_rule(path, policy)
        if rule and rule.get("copy_out") and COPIERS.match(cmd):
            redirect = re.search(r">\s*[\"']?" + re.escape(path.strip("'\"")), cmd)
            if not redirect and path_rule(copy_target(cmd), policy) is not rule:
                continue
        yield rule


def worst(rules):
    rules = [r for r in rules if r]
    return next((r for r in rules if r["effect"] == "deny"), rules[0] if rules else None)


def judge(event, policy):
    """Return the strictest rule this call breaks, or None."""
    data = event.get("tool_input")
    if not isinstance(data, dict):
        data = {}
    hits = []
    command = data.get("command")
    if isinstance(command, list):
        command = " ".join(str(c) for c in command)
    if isinstance(command, str):
        if event.get("tool_name") == "apply_patch" or command.lstrip().startswith("*** Begin Patch"):
            targets = re.findall(r"^\*\*\* (?:(?:Add|Update|Delete) File|Move to): (.+)$", command, re.M)
            hits += [path_rule(t, policy) for t in targets]
        else:
            for cmd in expand(command):
                hits += [r for r in policy["commands"] if re.search(r["match"], cmd, re.I)]
                hits += command_paths(cmd, policy)
    for key in ("file_path", "path", "notebook_path"):
        if isinstance(data.get(key), str):
            hits.append(path_rule(data[key], policy))
    return worst(hits)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--tool", choices=["claude", "codex", "gemini"], default="claude")
    args = parser.parse_args()
    try:
        event = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
        with open(os.path.join(HERE, "policy.json"), encoding="utf-8") as f:
            rule = judge(event, json.load(f))
    except Exception as err:  # A guard that cannot read its input must not wave it through.
        print(f"Guardrail error, so this call is blocked: {type(err).__name__}: {err}", file=sys.stderr)
        return 2
    if rule is None:
        return 0
    reason = f"Guardrail {rule['id']}: {rule['why']}"
    if rule["effect"] == "ask" and args.tool == "claude":
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse", "permissionDecision": "ask", "permissionDecisionReason": reason}}))
        return 0
    tail = "Ask the user to do this themselves." if rule["effect"] == "ask" else "Do not work around it. Choose a safer way or ask the user."
    print(f"{reason} {tail}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
