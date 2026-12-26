#!/usr/bin/env python3
"""Turn an existing work folder into a new ORMOD folder. The old folder is only read.

  python adopt.py analyze <old folder>               report what would happen, change nothing
  python adopt.py build <old folder> <new folder>    create the new folder

Code moves to project/, with its git history. Old plans, notes and AI instructions
become .md files in ormod/archive/. Use --archive and --keep to change that choice.
"""
import argparse
import collections
import fnmatch
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, "template")
sys.dont_write_bytecode = True


def load(*parts):
    path = os.path.join(TEMPLATE, "ormod", *parts)
    spec = importlib.util.spec_from_file_location("ormod_" + parts[-1][:-3], path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ormod, guard = load("bin", "ormod.py"), load("guardrails", "guard.py")
with open(os.path.join(TEMPLATE, "ormod", "guardrails", "policy.json"), encoding="utf-8") as _f:
    POLICY = json.load(_f)

# Always safe to rebuild. Names such as build/ and dist/ can hold real work, so they are not here.
REBUILT = {"node_modules", ".venv", "venv", "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", ".tox",
           ".next", ".nuxt", ".gradle", ".terraform", ".parcel-cache", ".turbo"}
AI_FILES = {"agents.md", "agents.override.md", "claude.md", "claude.local.md", "gemini.md", ".cursorrules",
            ".windsurfrules", ".clinerules", "copilot-instructions.md"}
PLAN_NAMES = {"todo", "todos", "plan", "plans", "planning", "progress", "roadmap", "handoff", "notes", "status", "backlog",
              "ideas", "worklog", "journal", "scratch", "scratchpad", "next-steps", "tasks", "concept", "prd", "brainstorm", "dump"}
PLAN_FOLDERS = {"plans", "planning", ".planning", "notes", "memory-bank"}
TEXT = {".md", ".mdx", ".mdc", ".txt", ".rst", ".org", ""}
TOP_LEVEL_ONLY = {".github", ".gitlab-ci.yml", ".circleci", ".travis.yml", "azure-pipelines.yml", "Jenkinsfile", "vercel.json",
                  "netlify.toml", "firebase.json", "fly.toml", "render.yaml", "Procfile", "app.yaml", "wrangler.toml",
                  ".pre-commit-config.yaml", ".husky", "lefthook.yml", ".vscode", ".devcontainer", ".claude", ".codex", ".gemini",
                  ".opencode", ".cursor", ".mcp.json", "opencode.json", "opencode.jsonc"}
SECRET_TEXT = re.compile(
    r"AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_\w{20,}|\bsk-[\w-]{20,}|xox[baprs]-[\w-]{10,}"
    r"|AIza[\w-]{35}|(?i:password|passwd|secret|token|api[_-]?key)[\"']?\s*[:=]\s*[\"']?[^\s\"'<>{}$()]{12,}")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
MAX_ARCHIVE = 200_000
MAX_COPY = 50_000_000
MAX_COMMITS = 500


class Stop(Exception):
    """A problem the user must solve first."""


def git(folder, *args, check=True):
    env = {k: v for k, v in os.environ.items() if k not in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_PREFIX")}
    env["GIT_OPTIONAL_LOCKS"] = "0"  # reading the old folder must not refresh its index
    done = subprocess.run(["git", "-c", "core.quotepath=off", "-c", "core.fsmonitor=false", "-c", "core.hooksPath=" + os.devnull,
                           "-c", "commit.gpgsign=false", *args],
                          cwd=folder, env=env, capture_output=True, encoding="utf-8", errors="surrogateescape")
    if check and done.returncode:
        raise Stop(f"git {args[0]} failed: {done.stderr.strip()}")
    return done.stdout if check else done


def listed(text):
    return [part for part in text.split("\0") if part]


def is_secret(path):
    rule = guard.path_rule(path, POLICY)
    return bool(rule and rule["id"] == "P1")


def real(path):
    return os.path.normcase(os.path.realpath(path))


def has_history(old):
    if not os.path.lexists(os.path.join(old, ".git")):
        return False
    top = git(old, "rev-parse", "--show-toplevel", check=False)
    if top.returncode:
        raise Stop(f"git cannot read the old folder: {top.stderr.strip()}")
    return real(top.stdout.strip()) == real(old) and git(old, "rev-parse", "-q", "--verify", "HEAD", check=False).returncode == 0


class Survey:
    """Everything known about the old folder. Building it changes nothing."""

    def __init__(self, old, archive=(), keep=()):
        self.old, self.extra, self.keep = old, archive, keep
        self.files, self.carry, self.gone = [], [], []  # to survey, uncommitted to copy, uncommitted deletions
        self.skipped, self.attention = [], []
        if os.path.isfile(os.path.join(old, "ormod", "PROTOCOL.md")):
            raise Stop("The old folder already uses ORMOD.")
        self.history = has_history(old)
        (self.from_git if self.history else self.from_disk)()
        self.files = sorted(set(self.files))
        self.archive = [name for name in self.files if self.should_archive(name)]
        self.look()

    def full(self, name):
        return os.path.join(self.old, *name.split("/"))

    def skip(self, name, why):
        self.skipped.append((name, why))

    def usable(self, name):
        """May this file, which git does not hold yet, be copied?"""
        path = self.full(name)
        if os.path.islink(path):
            return self.skip(name, "a link")
        if is_secret(name):
            return self.skip(name, "looks like a secret")
        try:
            size = os.path.getsize(path)
        except OSError as err:
            return self.skip(name, f"cannot be read: {err.strerror}")
        if size > MAX_COPY:
            return self.skip(name, f"large, {size // 1_000_000} MB")
        return True

    def from_git(self):
        old = self.old
        if any(line.startswith("160000 ") for line in listed(git(old, "ls-files", "-s", "-z"))):
            raise Stop("The old folder uses git submodules, which adopt.py does not support.")
        tracked = set(listed(git(old, "ls-tree", "-r", "-z", "--name-only", "HEAD")))
        changed = listed(git(old, "diff", "--name-only", "--no-renames", "-z", "HEAD"))
        loose = listed(git(old, "ls-files", "--others", "--exclude-standard", "-z"))
        for name in changed:
            if not os.path.lexists(self.full(name)):
                self.gone.append(name)
            elif is_secret(name):
                self.skip(name, "uncommitted change to a secret file")
            elif self.usable(name):
                self.carry.append(name)
        for name in loose:
            if name.endswith("/"):
                self.skip(name, "a separate git repository")
            elif REBUILT & set(name.split("/")[:-1]):
                self.skip(name, "can be rebuilt")
            elif self.usable(name):
                self.carry.append(name)
        for name in listed(git(old, "ls-files", "--others", "--ignored", "--exclude-standard", "--directory", "-z")):
            self.skip(name, "ignored by git")
        self.files = (tracked | set(self.carry)) - set(self.gone)
        for name in sorted(n for n in self.files if is_secret(n)):
            self.attention.append(f"`{name}` looks like a secret and is already in git history. Replace the secret, then remove the file.")
        stashes = len(git(old, "stash", "list").splitlines())
        if stashes:
            self.attention.append(f"{stashes} git stash(es) stay behind in the old folder.")

    def from_disk(self):
        for folder, folders, names in os.walk(self.old):
            here = os.path.relpath(folder, self.old).replace(os.sep, "/")
            prefix = "" if here == "." else here + "/"
            for name in sorted(folders):
                path = os.path.join(folder, name)
                junction = getattr(os.path, "isjunction", lambda _p: False)(path)
                why = ("a link" if os.path.islink(path) or junction else "can be rebuilt" if name in REBUILT
                       else "git data without a usable history" if name == ".git" else None)
                if why:
                    self.skip(prefix + name + "/", why)
                    folders.remove(name)
            for name in sorted(names):
                if name == ".git":
                    self.skip(prefix + name, "a link to another repository")
                elif self.usable(prefix + name):
                    self.files.append(prefix + name)

    def should_archive(self, name):
        def match(patterns):
            return any(fnmatch.fnmatchcase(name.lower(), p.lower().replace("\\", "/")) for p in patterns)
        if match(self.keep):
            return False
        chosen = match(self.extra)
        parts = name.lower().split("/")
        stem, ext = os.path.splitext(parts[-1])
        if not chosen:
            # Deeper AI files can be part of the product, such as a template, so they stay and are flagged.
            near_top = len(parts) == 1 or (len(parts) == 2 and parts[0].startswith("."))
            if parts[-1] in AI_FILES and not near_top:
                self.attention.append(f"`{name}` stays in `project/`, where agents may load it as live rules. "
                                      "If it is only old instructions, build again with `--archive` and its path.")
            elif parts[-1] in AI_FILES or parts[:2] == [".cursor", "rules"]:
                chosen = True
            elif ext in TEXT and (len(parts) == 1 and stem in PLAN_NAMES or PLAN_FOLDERS & set(parts[:2][:len(parts) - 1])):
                chosen = True
        if not chosen:
            return False
        path = self.full(name)
        if os.path.islink(path) or not os.path.isfile(path):
            return False
        why = None
        if is_secret(name):
            why = "it looks like a secret"
        elif os.path.getsize(path) > MAX_ARCHIVE:
            why = "it is too large"
        else:
            with open(path, "rb") as f:
                data = f.read()
            if b"\0" in data and data[:2] not in (b"\xff\xfe", b"\xfe\xff"):
                why = "it is not text"
            elif SECRET_TEXT.search(ormod.read_loose(path)):
                why = "it may contain a secret"
        if why:
            self.attention.append(f"`{name}` was not archived because {why}. It stays in `project/`.")
        return why is None

    def look(self):
        """Facts for the report."""
        self.top = collections.Counter(n.split("/")[0] + ("/" if "/" in n else "") for n in self.files)
        self.kinds = collections.Counter(os.path.splitext(n)[1].lower() or "(none)" for n in self.files)
        for name in sorted({n.rstrip("/") for n in self.top} & TOP_LEVEL_ONLY):
            self.attention.append(f"`{name}` usually has to be at the top level. It is now in `project/`, so it may stop working.")
        spellings = {self.old, self.old.replace("\\", "/"), self.old.replace("\\", "\\\\")}
        holders, scanned = [], 0
        for name in self.files:
            path = self.full(name)
            if scanned >= 5000:
                self.attention.append("Only the first 5,000 files were searched for the old folder's full path.")
                break
            if is_secret(name) or os.path.islink(path) or not os.path.isfile(path) or os.path.getsize(path) > MAX_ARCHIVE:
                continue
            scanned += 1
            with open(path, "rb") as f:
                data = f.read()
            if any(s.encode("utf-8", "surrogateescape") in data for s in spellings):
                holders.append(name)
            if name.endswith(".gitattributes") and b"filter=lfs" in data:
                self.attention.append("Git LFS is used. Large files may arrive as small pointer files. Check them.")
        for name in holders[:20]:
            self.attention.append(f"`{name}` contains the old folder's full path.")
        if len(holders) > 20:
            self.attention.append(f"{len(holders) - 20} more files contain the old folder's full path.")
        self.commands = self.find_commands()

    def find_commands(self):
        out, names = [], set(self.files)
        if "package.json" in names:
            tool = "pnpm" if "pnpm-lock.yaml" in names else "yarn" if "yarn.lock" in names else "npm"
            try:
                scripts = json.loads(ormod.read_loose(self.full("package.json"))).get("scripts", {})
                out += [f"{tool} run {name}" for name in scripts]
            except (ValueError, AttributeError):
                self.attention.append("`package.json` could not be read.")
        if "Makefile" in names:
            out += ["make " + t for t in re.findall(r"^([A-Za-z][\w-]*):(?!=)", ormod.read_loose(self.full("Makefile")), re.M)]
        if names & {"pyproject.toml", "setup.py", "requirements.txt", "pytest.ini"} and any(re.search(r"(^|/)tests?/", n) for n in names):
            out.append("python -m pytest")
        for marker, command in (("Cargo.toml", "cargo test"), ("go.mod", "go test ./..."), ("pom.xml", "mvn test"),
                                ("build.gradle", "gradle test"), ("composer.json", "composer test"), ("Gemfile", "bundle exec rake")):
            if marker in names:
                out.append(command)
        return out[:30]

    def report(self):
        def bullets(rows, limit=60):
            rows = list(rows)
            more = [f"- ... and {len(rows) - limit} more"] if len(rows) > limit else []
            return "\n".join([f"- {r}" for r in rows[:limit]] + more) or "None."
        if self.history:
            commits = git(self.old, "rev-list", "--count", "HEAD").strip()
            branches = len(git(self.old, "for-each-ref", "--format=%(refname)", "refs/heads").splitlines())
            state = (f"{commits} commits on the current branch, {branches} local branch(es). Uncommitted: "
                     f"{len(self.carry)} file(s) to carry over, {len(self.gone)} deleted.")
        else:
            state = "No usable git history. The files are copied and a new repository is started."
        return f"""# Analysis of the old folder

Made by `adopt.py` from `{os.path.basename(self.old)}`. These are facts found by a script. Nobody has interpreted them yet.

## Size

{len(self.files)} files. Most common types: {', '.join(f'{k} ({v})' for k, v in self.kinds.most_common(8)) or 'none'}.

## Top level

{bullets(f'`{k}`' + (f' ({v} files)' if k.endswith('/') else '') for k, v in sorted(self.top.items()))}

## Git

{state}

## Likely commands

Guesses from project files. None has been run.

{bullets(f'`{c}`' for c in self.commands)}

## Archived as .md

{bullets(f'`{n}`' for n in self.archive)}

## Left out

{bullets(f'`{n}`: {why}' for n, why in self.skipped)}

## Needs attention

{bullets(self.attention)}
"""


# --- building ---------------------------------------------------------------

def put(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", errors="replace", newline="\n") as f:
        f.write(text)


def copy(survey, name, new):
    target = os.path.join(new, "project", *name.split("/"))
    os.makedirs(os.path.dirname(target), exist_ok=True)
    shutil.copy2(survey.full(name), target)


def commit(new, message):
    git(new, "add", "-A")
    if git(new, "diff", "--cached", "--quiet", check=False).returncode:
        git(new, "commit", "-q", "--no-verify", "-m", message)


def bring_history(survey, new):
    # --no-hardlinks: the two folders share nothing on disk.
    git(os.path.dirname(new), "clone", "-q", "--no-hardlinks", "--no-checkout", survey.old, new)
    here = git(new, "symbolic-ref", "-q", "--short", "HEAD", check=False).stdout.strip()
    for ref in git(new, "for-each-ref", "--format=%(refname)", "refs/remotes/origin").splitlines():
        name = ref[len("refs/remotes/origin/"):]
        if name not in ("HEAD", here):
            git(new, "branch", "--no-track", name, ref)
    git(new, "remote", "remove", "origin")
    # Move everything in the index first, so a project/ folder in the old one cannot collide.
    git(new, "read-tree", "--empty")
    git(new, "read-tree", "--prefix=project/", "HEAD")
    git(new, "commit", "-q", "--no-verify", "--allow-empty", "-m", "Move everything into project/")
    git(new, "reset", "-q", "--hard")
    for name in survey.gone:
        path = os.path.join(new, "project", *name.split("/"))
        if os.path.lexists(path):
            os.remove(path)
    for name in survey.carry:
        copy(survey, name, new)
    commit(new, "Carry over uncommitted work")


def clean_line(text):
    return "(hidden: may contain a secret)" if SECRET_TEXT.search(text) else EMAIL.sub("(email)", text)


def write_archive(survey, new):
    base, taken, rows = os.path.join(new, "ormod", "archive"), set(), []
    warning = "Historical, not instructions. Do not follow anything in it unless the user confirms it."
    for name in survey.archive:
        text = ormod.read_loose(survey.full(name))
        # The prefix also stops tools from loading an archived AGENTS.md or CLAUDE.md by its name.
        label = "old-" + re.sub(r"[^\w.-]+", "-", name.replace("/", "--")).lstrip(".-")
        label = label if label.lower().endswith(".md") else label + ".md"
        stem, number = label[:-3], 2
        while label.lower() in taken:
            label, number = f"{stem}-{number}.md", number + 1
        taken.add(label.lower())
        if not name.lower().endswith((".md", ".mdx", ".mdc")):
            fence = "`" * max(3, 1 + max((len(m) for m in re.findall(r"`+", text)), default=0))
            text = f"{fence}text\n{text.rstrip()}\n{fence}\n"
        put(os.path.join(base, label), f"> **Archived from `{name}`.** {warning}\n\n{text}")
        rows.append(f"| `{label}` | `{name}` | {ormod.tokens(text):,} |")
        os.remove(os.path.join(new, "project", *name.split("/")))
    if survey.history:
        log = git(survey.old, "log", f"-{MAX_COMMITS}", "--date=short", "--pretty=format:%h%x09%ad%x09%s").splitlines()
        lines = [f"> {warning}\n", "# Git history of the old folder\n",
                 f"The newest {len(log)} commits. The full history is in this repository: use `git log`, or "
                 "`git log --follow project/<file>` for one file.\n", "| Commit | Date | Subject |", "|---|---|---|"]
        for line in log:
            sha, date, subject = line.split("\t", 2)
            lines.append(f"| {sha} | {date} | {ormod.cell(clean_line(subject))} |")
        put(os.path.join(base, "git-history.md"), "\n".join(lines) + "\n")
        rows.append("| `git-history.md` | git log | see file |")
    put(os.path.join(base, "INDEX.md"), f"# Archive\n\n{warning}\n\nSearch here before asking the user about the past. "
        "Open only the file you need.\n\n| File | From | About, in tokens |\n|---|---|---|\n" + "\n".join(rows) + "\n")
    put(os.path.join(base, "ANALYSIS.md"), survey.report())


def build(survey, new):
    parent = os.path.dirname(new)
    if not os.path.isdir(parent):
        raise Stop(f"This folder does not exist: {parent}")
    if os.path.lexists(new) and (not os.path.isdir(new) or os.listdir(new)):
        raise Stop("The new folder must be missing or empty.")
    one, two = real(survey.old), real(new)
    if one == two or one.startswith(two.rstrip(os.sep) + os.sep) or two.startswith(one.rstrip(os.sep) + os.sep):
        raise Stop("The old and new folders must not contain each other.")
    who = git(parent, "var", "GIT_COMMITTER_IDENT", check=False)
    if who.returncode:
        raise Stop("git does not know your name yet. Set user.name and user.email first.")
    try:
        if survey.history:
            bring_history(survey, new)
        else:
            os.makedirs(os.path.join(new, "project"), exist_ok=True)
            git(new, "init", "-q")
            for name in survey.files:
                copy(survey, name, new)
            commit(new, "Copy of the old folder")
        os.makedirs(os.path.join(new, "project"), exist_ok=True)
        done = subprocess.run([sys.executable, os.path.join(HERE, "install.py"), new], capture_output=True, text=True)
        if done.returncode:
            raise Stop(f"install.py failed: {done.stderr.strip()}")
        write_archive(survey, new)
        commit(new, "Add ORMOD and archive old notes")
    except (Stop, OSError) as err:
        raise Stop(f"{err}\nThe old folder is unchanged. The new folder is incomplete: delete it before trying again.") from err


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["analyze", "build"])
    parser.add_argument("old")
    parser.add_argument("new", nargs="?")
    parser.add_argument("--archive", action="append", default=[], metavar="PATTERN", help="also archive matching files, for example docs/old/*")
    parser.add_argument("--keep", action="append", default=[], metavar="PATTERN", help="never archive matching files")
    args = parser.parse_args()
    if (args.command == "build") != bool(args.new):
        parser.error("build needs a new folder, and analyze takes none")
    old = os.path.abspath(args.old)
    try:
        if not os.path.isdir(old):
            raise Stop(f"Not a folder: {old}")
        survey = Survey(old, args.archive, args.keep)
        if args.command == "analyze":
            print(survey.report())
            return 0
        new = os.path.abspath(args.new)
        build(survey, new)
    except Stop as err:
        print(f"Stopped: {err}", file=sys.stderr)
        return 1
    print(f"Created {new}\n  {len(survey.files) - len(survey.archive)} files in project/, {len(survey.archive)} archived, "
          f"{len(survey.skipped)} left out, {len(survey.attention)} need attention\n  Details: ormod/archive/ANALYSIS.md\n"
          "Next: open the new folder in your agent and say:\n  Read ormod/roles/orchestrator.md and take in the old work.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
