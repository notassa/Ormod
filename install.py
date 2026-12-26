#!/usr/bin/env python3
"""Install ORMOD into a project. Never replaces a file you already have.

  python install.py <project folder> [--dry-run]

AGENTS.md and CLAUDE.md get a short marked block if they already exist.
Any other existing file is left alone and listed, so you can merge it yourself.
"""
import argparse
import os
import sys

SOURCE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "template")
START = "<!-- ORMOD:START -->"
HOOK_FILES = (".claude/settings.json", ".codex/hooks.json", ".gemini/settings.json")


def read(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return f.read()


def template_files():
    for folder, folders, names in os.walk(SOURCE):
        folders[:] = sorted(d for d in folders if d not in ("__pycache__", ".logs"))
        for name in sorted(names):
            if not name.endswith(".pyc"):
                yield os.path.relpath(os.path.join(folder, name), SOURCE).replace(os.sep, "/")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("target")
    parser.add_argument("--dry-run", action="store_true", help="show what would happen, change nothing")
    args = parser.parse_args()
    target = os.path.abspath(args.target)
    if not os.path.isdir(target):
        sys.exit(f"Not a folder: {target}")
    if (os.path.normcase(os.path.realpath(target)) + os.sep).startswith(os.path.normcase(os.path.realpath(SOURCE)) + os.sep):
        sys.exit("The target is the template itself.")
    python = "python" if os.name == "nt" else "python3"
    empty = not [n for n in os.listdir(target) if n != ".git"]
    added, extended, same, kept = [], [], [], []
    for name in template_files():
        text = read(os.path.join(SOURCE, name)).replace("\r\n", "\n")
        if name in HOOK_FILES:
            text = text.replace('"python ', f'"{python} ').replace('"python"', f'"{python}"')
        path = os.path.join(target, name)
        if not os.path.lexists(path):
            added.append(name)
            if not args.dry_run:
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "w", encoding="utf-8", newline="\n") as f:
                    f.write(text)
            continue
        if not os.path.isfile(path):
            kept.append(name)
            continue
        try:
            current = read(path)
        except UnicodeDecodeError:
            kept.append(name)
            continue
        if current.replace("\r\n", "\n") == text:
            same.append(name)
        elif name in ("AGENTS.md", "CLAUDE.md"):
            present = START in current if name == "AGENTS.md" else "@AGENTS.md" in current
            if present:
                same.append(name)
                continue
            extended.append(name)
            if not args.dry_run:
                eol = "\r\n" if "\r\n" in current else "\n"
                gap = "" if current.endswith("\n") or not current else eol
                with open(path, "a", encoding="utf-8", newline="") as f:
                    f.write(gap + eol + text.replace("\n", eol))
        else:
            kept.append(name)
    print(("Dry run. " if args.dry_run else "") + f"{len(added)} added, {len(extended)} extended, "
          f"{len(same)} already there, {len(kept)} kept as yours")
    for name in extended:
        print(f"  extended: {name}")
    for name in kept:
        note = "  <- guardrails or tool settings: merge this one by hand" if name.startswith((".", "opencode")) else ""
        print(f"  kept yours: {name}{note}")
    if kept:
        print(f"  Compare with: {SOURCE}")
    extras = [("for-ai/dump.md", "write rough ideas here")] + ([("project/.gitkeep", "the software goes in project/")] if empty else [])
    for name, why in extras:
        path = os.path.join(target, name)
        if not os.path.lexists(path):
            if not args.dry_run:
                os.makedirs(os.path.dirname(path), exist_ok=True)
                open(path, "x").close()
            print(f"  created: {name}  ({why})")
    if not args.dry_run:
        print("Next: open the project in your agent and give it a goal.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
