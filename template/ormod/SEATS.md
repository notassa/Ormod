# Seats

Who sits in which role. Edit this table for your project. Any vendor can take any seat, because each role is a plain file.

| Role | Seat | Model |
|---|---|---|
| Orchestrator | Claude, ChatGPT, Gemini, or DeepSeek Pro through OpenCode | Your strongest available |
| Worker | Any | Strong by default. Use a lighter model only for routine, easily checked tasks |
| Auditor | Any | At least as strong as the worker |
| Second auditor (high risk only) | A different vendor from the first | Strong. A light model adds little |

A cheap worker that fails two audits costs more than a strong one that passes. If a lighter model fails once, move the repair to a stronger one.

## Start a role by hand

Paste one line into any tool opened at the project root:

```text
Read ormod/roles/orchestrator.md and follow it. Goal: <your goal>
Read ormod/roles/worker.md, then do ormod/runs/001-name/tasks/01-name/BRIEF.md
Read ormod/roles/auditor.md, then audit ormod/runs/001-name/tasks/01-name/BRIEF.md
```

`python ormod/bin/ormod.py next` prints the right line for the current state.

## Start a role from a terminal

| Tool | Command |
|---|---|
| Claude Code | `claude -p "<line>"` |
| Codex | `codex exec --sandbox workspace-write "<line>"` |
| Gemini CLI | `gemini -p "<line>"` |
| OpenCode | `opencode run "<line>"` |

Inside one tool, use its own `ormod-worker` and `ormod-auditor` subagents. They point to the same role files.

## Before trusting the guardrails

- **Python 3.9+** must be on the path. The guard needs it. After opening the project on a different system, run `ormod.py check`. If the hooks name the wrong Python command, `ormod.py sync` repairs them.
- **Codex** asks you to review and trust project hooks before they run.
- **Gemini CLI** treats changed project hooks as new and warns you.
- **OpenCode** uses permission patterns in `opencode.jsonc`, not the guard script.
- Start every tool at the project root.
