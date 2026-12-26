#!/usr/bin/env python3
"""Run every test in parallel and print a short result. Files with many tests are split into parts."""
import concurrent.futures
import glob
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = sorted(glob.glob(os.path.join(HERE, "test_*.py"))) + sorted(
    glob.glob(os.path.join(HERE, "..", "template", "ormod", "scripts", "tests", "test_*.py")))


WORKERS = min(6, os.cpu_count() or 1)


def parts(path, size=4):
    """Each test makes its own temporary project, so parts never touch each other."""
    with open(path, encoding="utf-8") as f:
        found = re.findall(r"^class (\w+)|^    def (test_\w+)", f.read(), re.M)
    names, current = [], ""
    for cls, test in found:
        current = cls or current
        if test:
            names.append(f"{current}.{test}")
    return [(path, names[i:i + size]) for i in range(0, len(names), size)]


def run(job):
    path, names = job
    start = time.time()
    done = subprocess.run([sys.executable, "-B", path, *names], capture_output=True, text=True,
                          encoding="utf-8", errors="replace", cwd=HERE)
    return path, names, done, time.time() - start


jobs = [job for path in FILES for job in parts(path)]
started = time.time()
with concurrent.futures.ThreadPoolExecutor(max_workers=WORKERS) as pool:
    results = list(pool.map(run, jobs))
failed = total = 0
for path, names, done, seconds in results:
    total += len(names)
    ran = re.search(r"^Ran (\d+) test", done.stderr, re.M)
    if done.returncode or not ran or int(ran.group(1)) != len(names):
        failed += 1
        print(f"FAIL {os.path.basename(path)}\n{done.stderr}")
print(f"{total} tests in {len(jobs)} parts, {failed} part(s) failed, {time.time() - started:.1f}s")
sys.exit(1 if failed else 0)
