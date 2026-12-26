# ORMOD

ORMOD is a file-based orchestration model for software development with AI agents. It plans small tasks, proves each one, and lets another agent pick up where the last one stopped.

- **Three roles.** An orchestrator plans, workers build, and an auditor checks independently.
- **State lives in files.** Any agent can pick up a role by reading a folder.
- **Fresh, small context.** Every task gets a new session that loads only what it needs.
- **Your ideas are questioned first.** Write rough notes. The orchestrator challenges them and asks before planning.
- **Rules and guardrails.** Rules guide the work. Guardrails block dangerous commands before they run.
- **Reusable scripts.** Repeated work is saved as tested scripts, not rebuilt.

The files are written so that agents from different vendors can share the work, though only Claude has been tested so far (see [Limits](#limits)). You can also use it for writing and research. The reasoning and its evidence are in [the study](docs/research/orchestration.md).

## Install

You need Python 3.9 or newer. From this folder, on Windows:

```powershell
python install.py "C:\path\to\your\project"
```

On Linux or macOS, use `python3` here and in every command below:

```bash
python3 install.py ~/path/to/your/project
```

The installer never replaces your files. If you already have an `AGENTS.md` or `CLAUDE.md`, it adds a short marked block. It lists any other file it left alone, and tool settings on that list need merging by hand for the guardrails to work. Add `--dry-run` to preview.

You can also copy everything inside `template/`, including the hidden folders. On macOS or Linux, use the installer, since it sets the right Python command.

### Moving a project between systems

The guardrails start with `python` on Windows and `python3` elsewhere. If that command is missing on your computer, the guard cannot start. After opening the project on another system, run:

```powershell
python ormod/bin/ormod.py check
```

If it says the guardrails are off, run `ormod.py sync` to repair the hook files. If Windows and Linux users share one repository, they may keep changing that line back and forth, unless every computer has a command both can use.

## Or adopt an existing work folder

This builds a **new** folder in ORMOD's layout. The old folder is only read.

```powershell
python adopt.py analyze "C:\path\to\old"
```

```powershell
python adopt.py build "C:\path\to\old" "C:\path\to\new"
```

- Code moves to `project/`, with its git history and uncommitted work.
- The git log and top-level AI instructions, plans and notes become `.md` files in `ormod/archive/`. Agents consult them but do not obey them. Change the choice with `--archive` and `--keep`.
- Files that git ignores, rebuildable folders and new secret files are left behind and listed. A secret already in git history comes along with that history, and is flagged.
- **Some settings may break**, because files such as `.github/` are no longer at the top level. `ormod/archive/ANALYSIS.md` lists them.
- Git submodules are not supported.

## First run

1. Open your agent at the project root.
2. Give it a goal, or write rough ideas in `for-ai/dump.md` and ask it to read them. You can drop other files in `for-ai/` too.
3. Answer its questions, then approve the plan it shows you.

It then runs by itself. It comes back to you for anything irreversible, or after two failed audits on a task. Small jobs skip all this: one agent does the work and proves it.

## Switch agents at any time

```powershell
python ormod/bin/ormod.py next
```

This prints where work stopped and the line to paste into the next agent, for example:

```text
Read ormod/roles/worker.md, then do ormod/runs/001-login/tasks/02-form/BRIEF.md
```

Choose which vendor sits in each role in `ormod/SEATS.md`.

## What is where

| Path in your project | Purpose |
|---|---|
| `AGENTS.md` | Entry point that every tool reads |
| `for-human/` | For you: the concept, ideas, dictionary, progress and history |
| `for-ai/` | From you: `dump.md` and any files. Agents never change it, and git ignores it |
| `project/` | The software, in a new or adopted folder. Otherwise your code stays where it is |
| `ormod/roles/` | What each role does |
| `ormod/rules/` | Core rules, plus topic rules loaded on request |
| `ormod/guardrails/` | One policy, enforced in each tool |
| `ormod/facts/` | Lasting facts and decisions |
| `ormod/scripts/` | Reusable scripts and their index |
| `ormod/runs/` | Plans, briefs, reports and audits |
| `ormod/INTAKE.md` | How ideas and old work are taken in |
| `.claude/`, `.codex/`, `.gemini/`, `.opencode/`, `opencode.jsonc` | Thin connections for each tool |

Other commands: `ormod.py new`, `dump`, `status`, `check`, `scope` and `sync`. Run `python ormod/bin/ormod.py --help`.

## Limits

- **Guardrails catch mistakes. They are not a sandbox.** Pattern matching can be bypassed, so keep your tool's own permission prompts on.
- **Only Claude has run the roles so far.** The Codex, Gemini CLI and OpenCode files follow their official documentation of December 2026, but have not been run in those tools. The guard was tested with simulated events, not inside a live session of any tool. Try a harmless blocked command first, such as `git push --force --dry-run`.
- **Tested on Windows and Linux, not macOS.** Linux was tested in containers with Python 3.9 and 3.13.
- **Codex needs you to trust the project's hooks** before they run.
- **Auditing costs tokens.** In our small trial, worker plus auditor used about 2.3 times the tokens of one agent, and both results were correct. Use the full process where a mistake would cost more. See [the trials](docs/research/trials.md).

## Develop

```powershell
python tests/run.py
```

After changing `policy.json`, run `python template/ormod/bin/ormod.py sync`.

## Credits

Ideas adapted from [Jake Van Clief's ICM](https://github.com/RinDig/Interpretable-Context-Methodology), [Matt Pocock's skills](https://github.com/mattpocock/skills), [pstack](https://github.com/cursor/plugins/tree/main/pstack) by Lauren Tan, and [Cloudflare's Code Mode](https://blog.cloudflare.com/code-mode/). The text here is original.
