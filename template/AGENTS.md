<!-- ORMOD:START -->
# ORMOD

This project uses ORMOD: roles, rules and handoffs live in files, so any agent can continue the work.

**Given a role or a task path?** Read `ormod/roles/<role>.md` and follow it. Nothing else here applies to you.

**Otherwise, pick by size:**

- **Question or small change** (one sitting, easy to verify): do it yourself. Read `ormod/rules/CORE.md`, make the change, run the proof, and report the result.
- **Anything larger, risky or resumed:** act as orchestrator. Read `ormod/roles/orchestrator.md`.

**Where things are**

| Need | Path |
|---|---|
| Project facts and commands | `ormod/facts/PROJECT.md` |
| The idea, open ideas, meaning of terms | `for-human/CONCEPT.md`, `IDEAS.md`, `DICTIONARY.md` |
| Files the user dropped in | `for-ai/`: never change it. Read `ormod/INTAKE.md` first |
| Current work | `ormod/runs/`, highest number, `STATE.md` |
| Reusable scripts | `ormod/scripts/INDEX.md` |
| How handoffs work | `ormod/PROTOCOL.md` |

Commands here say `python`. Use `python3` if that is missing. Load a file only when you need it.
<!-- ORMOD:END -->
