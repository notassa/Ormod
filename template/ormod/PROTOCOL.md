# Protocol

How work moves between agents. The orchestrator reads this. Workers and auditors only need their role file.

## Effort tiers

| Tier | Use when | Agents |
|---|---|---|
| Solo | One sitting, easy to verify, easy to undo | One. No run folder. |
| Standard | Several steps, or mistakes are costly | One worker at a time, one auditor per task |
| Parallel | Tasks are unblocked and share no files | Up to three workers, each on its own branch or worktree |

Choose the lowest tier that fits. Write the reason in `PLAN.md`.

## Approach

The tier sets how many agents work. The approach sets when the user is consulted. Write it in `PLAN.md`.

| Approach | Use when | How |
|---|---|---|
| direct | The goal is clear | One run |
| prototype first | The user will only know it when they see it | Two runs. The first ends with a throwaway version for the user to judge. The second builds the real one, with new briefs |
| staged | Mistakes are costly or hard to undo | Two runs. The first ends with a design for the user to approve. The second builds it |

## Fresh context

One session does one task, one round and one role. A repair, a takeover and an audit each start a new session. Never give a session a second task, even a small one: leftovers from the first cost tokens and mislead it. Everything a session needs is in its brief, so a gap is fixed in the brief, not in chat.

Keep Inputs small. Name sections instead of whole files. `check` notes a brief that asks for too much.

## Run folder

```text
ormod/runs/001-short-name/
  PLAN.md      goal, tier, task list, approval
  STATE.md     the only record of status
  tasks/01-short-name/
    BRIEF.md   REPORT-1.md   AUDIT-1.md   REPORT-2.md ...
    scripts/   one-off scripts for this task
```

## One writer per file

| File | Writer |
|---|---|
| `PLAN.md`, `STATE.md`, `BRIEF.md`, `ormod/facts/`, `ormod/scripts/INDEX.md` | Orchestrator |
| `for-human/CONCEPT.md`, `IDEAS.md`, `DICTIONARY.md` | Orchestrator and user |
| `for-human/PROGRESS.md`, `HISTORY.md` | `ormod.py status` only |
| `for-ai/` | User only |
| `REPORT-n.md` and files in the brief's Scope | Worker |
| `AUDIT-n.md` | Auditor |

A finished report or audit is never edited. The next round gets the next number.

## Status

| Status | Meaning | Next |
|---|---|---|
| `ready` | Brief is written | Start a worker when its blockers are `done` |
| `working` | A worker has it | Wait for `REPORT-n.md` marked `complete` |
| `auditing` | An auditor has it | Wait for `AUDIT-n.md` |
| `repair` | Audit failed | Start a fresh worker on round n+1 |
| `done` | Latest audit is `PASS` | Nothing |
| `blocked` | Needs the user | Ask, then update the brief |

## Taking over

1. Open the newest run's `STATE.md`, or run `python ormod/bin/ormod.py next`.
2. Trust finished files. Do not redo work that has a passing audit.
3. If a task is `working` and its report is missing or `in progress`, the last worker stopped early. Start a fresh worker on the same round. It inspects the changes since the recorded base commit and continues.
4. If `STATE.md` disagrees with the files, the files win. Correct `STATE.md` first.

## Git

- Work on a branch named `ormod/<run>`. Commit locally once per round. Never push without the user.
- Record the commit each task starts from in the `Base` column. The scope check needs it.
- Parallel workers use separate branches or worktrees. The orchestrator merges them after each audit passes.
- With no git, write `-` as the base. The auditor then checks scope by reading.

## Stop and ask the user

- Before anything irreversible or public: push, publish, deploy, send, pay, or delete data.
- After two failed audits on one task.
- When a rule and the brief truly conflict, a criterion is wrong, or the plan needs new scope.
