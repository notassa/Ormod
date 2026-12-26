# Script index

Look here before writing a script. Run a listed script without reading its source. Use `--help` for options.

| Script | Does | Run | Side effects |
|---|---|---|---|
| `run_logged.py` | Runs a noisy command, saves full output, prints a short summary | `python ormod/scripts/run_logged.py -- <command>` | Writes a log in `ormod/.logs/`, plus whatever the command does |

## Adding a script

A task's script moves here when it is needed a second time, or clearly will be, and is long, easy to get wrong, or must give the same result every time. A short, simple script costs less to rewrite than to keep. The orchestrator moves it, with its test, after an audit confirms all of these:

- It takes arguments instead of fixed values, and has `--help`.
- It ran successfully on real work, and has a test. Here, tests live in `tests/test_<name>.py`.
- It prints a short summary, sends long output to a file, and uses exit codes.
- It changes nothing by default if it can delete, overwrite or send. An `--apply` option does that.
- It holds no secrets, and does not import another script here.

Fix a broken script here instead of copying it. Delete one that nobody uses.
