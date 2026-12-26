#!/usr/bin/env python3
"""Run a command, save its full output to a file, and print only a short summary.

Example: python ormod/scripts/run_logged.py -- npm test
Exits with the command's own exit code, or 124 on timeout.
"""
import argparse
import datetime
import os
import re
import shutil
import subprocess
import sys

PROBLEM = re.compile(r"\b(error|errors|failed|failure|fatal|exception|traceback|assert\w*)\b", re.I)
ZERO = re.compile(r"\b(0|no) (errors?|failed|failures?)\b", re.I)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--log", help="file for the full output (default: a new file in ormod/.logs)")
    parser.add_argument("--tail", type=int, default=8, help="last lines to show (default 8)")
    parser.add_argument("--problems", type=int, default=12, help="most problem lines to show (default 12)")
    parser.add_argument("--timeout", type=float, default=600, help="seconds before stopping (default 600)")
    parser.add_argument("command", nargs=argparse.REMAINDER, help="-- then the command")
    args = parser.parse_args()
    command = args.command[1:] if args.command[:1] == ["--"] else args.command
    if not command:
        parser.error("no command given after --")
    base = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".logs")
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    log = os.path.abspath(args.log or os.path.join(base, stamp + ".log"))
    os.makedirs(os.path.dirname(log), exist_ok=True)
    program = shutil.which(command[0])
    if program is None:
        print(f"command not found: {command[0]}", file=sys.stderr)
        return 127
    with open(log, "wb") as out:
        try:
            code = subprocess.run([program] + command[1:], stdout=out, stderr=subprocess.STDOUT,
                                  stdin=subprocess.DEVNULL, timeout=args.timeout).returncode
        except subprocess.TimeoutExpired:
            code = 124
    with open(log, encoding="utf-8", errors="replace") as f:
        lines = [line.rstrip()[:300] for line in f if line.strip()]
    print(f"exit {code} | {len(lines)} lines | log: {log}")
    tail = lines[-args.tail:] if args.tail > 0 else []
    if code != 0:
        hits = [x for x in lines[:len(lines) - len(tail)] if PROBLEM.search(ZERO.sub("", x))]
        for line in hits[:args.problems]:
            print("! " + line)
        if len(hits) > args.problems:
            print(f"! ... {len(hits) - args.problems} more in the log")
    for line in tail:
        print("  " + line)
    return code


if __name__ == "__main__":
    sys.exit(main())
