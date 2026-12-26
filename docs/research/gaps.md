# Gaps in the agent-orchestration research

Compiled 26 December 2026. It builds on [the study](orchestration.md) and [our trials](trials.md).

**Tags.** **[M]** measured in a study, **[P]** practitioner or vendor report, **[I]** our inference.

**How far to trust "not found".** We ran 18 web searches and collected 49 papers, mostly 2026 preprints. We cite 34 of them. For the central ones we read the abstract and searched the full text for methods, results and limitations. For others we relied mainly on the abstract. None was read cover to cover. "Not found" means those searches did not find it, not that it does not exist.

## The short version

We started with nine suspected gaps. Most are narrower than we thought.

| # | Question | Status |
|---|---|---|
| 1 | Do an orchestrator, worker and auditor beat one agent on code at equal cost? | **Mostly answered, against teams.** Our exact setup is untested |
| 2 | Can vendors swap roles through shared files? | **Open.** Only neighbouring cases are tested |
| 3 | What must a handoff contain? | **Partly answered.** Which fields matter is open |
| 4 | When does an audit pay for itself? | **Contested.** No rule found by task size or risk |
| 5 | When does a stored script pay back? | **Partly answered.** From about 3 uses to never |
| 6 | Do separate rule layers improve output? | **Open.** Related results show no effect |
| 7 | Do more rules mean less compliance? | **Answered for text, open for coding agents** |
| 8 | Do mixed-strength teams work? | **Contested.** It depends on the role and the task |
| 9 | Does any of this hold outside code? | **Thin.** A few narrow studies |

**The three gaps ORMOD is best placed to test:**

1. **Cross-vendor takeover** from files alone, between the real command-line tools.
2. **The full audit loop**, including a worker's right to dispute a finding, against one agent with the same budget.
3. **Which handoff fields matter**, by removing them one at a time.

## 1. Three roles against one agent, at equal cost

**Established**

- With shared limits on model calls, one well-tuned agent matched or beat hand-built teams on SWE-bench Lite across four models. It also beat HyperAgent, a published four-role coding team, 66.2% to 60.0% at about two-thirds of the cost. [M] ([study](https://arxiv.org/abs/2612.28759))
- With matched iteration limits, centralized teams scored 3.1% below one agent on SWE-bench Verified. [M] ([scaling study](https://arxiv.org/abs/2512.08296))
- A planner, coder and reviewer cost 3.22 times one strong call and solved no more tasks. [M] ([study](https://arxiv.org/abs/2610.37700); short, self-contained coding tasks)
- Across nine published studies, teams averaged slightly worse than single-agent baselines given repeated samples or a matched budget. [M] ([audit of studies](https://arxiv.org/abs/2611.17610))

**Contested**

- Teams still win in places, at a price. On ProgramBench they beat solo agents at three to seven times the cost. [M] ([study](https://arxiv.org/abs/2610.17471))
- Two coders plus a selection step beat one agent on DeepSWE, 65.49% to 55.75%, using more tokens. [M] ([OpenCollab](https://arxiv.org/abs/2609.38345))
- Teams helped older or weaker models on long searches. [M] ([same study as the first bullet](https://arxiv.org/abs/2612.28759))

**The gap:** we found no equal-budget test of a plan, build, independent audit and repair loop on repository work. HyperAgent has no auditor, and the planner, coder and reviewer study used small tasks without matching budgets.

## 2. Swapping vendors through shared files

**Established**

- Handoff notes helped in all nine pairings of three open-weight models from different makers. [M] ([Handoff Debt](https://arxiv.org/abs/2606.02875))
- Six receiving models from six vendors continued recorded histories. Structured state beat a recent transcript of equal length for five of the six. [M] ([HSC-Bench](https://arxiv.org/abs/2610.36523))
- Switching from a weak to a strong model mid-task recovered under half of the quality gap when the full history was passed on. Passing less history worked better. Going from strong to weak, the history helped. [M] ([Handoff Tax](https://arxiv.org/abs/2608.24358); switches stayed within one vendor)
- A shared file log across Codex, Grok and Claude Code has been built and described, but only as a case study by its author. [P] ([ESAA-Conversational](https://arxiv.org/abs/2606.23752))

**The gap:** we found no controlled test where Claude Code, Codex, Gemini CLI and OpenCode take over each other's unfinished work, and none where vendors also swap roles.

## 3. What a handoff must contain

**Established**

- Against the repository alone, any handoff context cut the next agent's median steps by 20% to 59% and prompt tokens by 42% to 63%. Gains in solved tasks were smaller and varied by model. [M] ([Handoff Debt](https://arxiv.org/abs/2606.02875))
- In that study, structured notes and free summaries performed about the same. The full trace saved the most steps, but it has no size limit. [M]
- Each short note written only from the previous note loses knowledge. Letting the writer see the original record recovered 44% to 83% of the loss for the two strongest models. Better instructions to the writer did not help. [M] ([study](https://arxiv.org/abs/2611.18642); game-like worlds, 300-character notes)
- Compaction summaries kept at most 16% of recurring details, against 79.1% for mechanical extraction. [M] ([Compact-Bench](https://arxiv.org/abs/2610.31710))

**Contested:** handoff format may matter little for strong models. In preregistered tests, no format effect held across task sets, and one agent reading everything was cheapest. [M] ([study](https://arxiv.org/abs/2612.04274); planning tasks, not code)

**The gap:** we found no test that removes single fields, such as failed attempts, base commit or open issues, to see which ones a successor needs.

## 4. When an audit pays for itself

**Evidence for**

- A critic with fresh context raised accuracy by 5.9 to 9.5 points on Terminal-Bench and 3.9 to 6.6 on SWE-bench Verified, at 1.00 to 1.25 times baseline cost. [M] ([study](https://arxiv.org/abs/2610.34577); one low-cost critic model, selected task subsets)
- The same study recommends giving the critic the task and the changes, not the full history.

**Evidence against**

- Review beat the stronger model working alone in only 9 of 96 pairings, at 2.6 to 2.8 times its cost. [M] ([study](https://arxiv.org/abs/2610.15897); open-weight models, one review call per answer)
- Pairing can hurt. Claude reviewing Codex raised its pass rate from 71.6% to 89.7%, but Codex reviewing Claude lowered it from 91.4% to 82.8%. [M] ([study](https://arxiv.org/abs/2607.21656); the reviewer could not run tests and always rewrote the program)
- A fresh session clearly beat a second review in the same session, but not a single review there. [M] ([study](https://arxiv.org/abs/2603.12123); 30 artifacts, one model)

**Why they may disagree [I].** The favourable study let the critic run checks and send findings back. In the Claude and Codex study the reviewer could not run anything, and in the 96-pairing study it made a single call. A further study points the same way: given official test results, five of six reviewers improved, and two judged every case correctly. With checks an agent could build itself, reviewers still rejected about two thirds of good work. [M] ([study](https://arxiv.org/abs/2610.01023))

**Our 2.3 times figure is not comparable.** We counted tokens on one tiny task, including startup. The 1.00 to 1.25 figure is money, with a cheap critic on larger tasks.

**The gap:** we found no measured rule for when to audit, based on task size, risk or model strength. We also found no test of a loop where the worker must reproduce a finding and may dispute it. The nearest result is about users: told to check a user's claim first, agents corrected 96% to 100% of false claims, but acted on 5 to 12 points fewer true ones. [M] ([study](https://arxiv.org/abs/2612.01056)) A dispute rule may carry the same cost. [I]

## 5. When a stored script pays back

**Established:** payback ranges widely.

| Setting | Payback in tokens |
|---|---|
| [Self-created skills](https://arxiv.org/abs/2605.27366), compared with human-written skills | About 3 uses |
| [Scripts for repeated database questions](https://arxiv.org/abs/2609.25299) | 7 to 53 uses |
| [Skills learned from an agent's own runs](https://arxiv.org/abs/2607.09711) | Never, on the subset tested |

All three are [M]. The second also found that a wrong script repeats its error exactly, and that most such failures passed its main check.

**The gap:** we found no way to predict payback from a script's length, difficulty or expected use. Our 54-line script fits the "never" end, but that was one run.

## 6. Separate rule layers

**Established:** nothing direct. Neighbouring results show no effect:

- File layout had no detectable effect on following one trivial rule. [M] ([study](https://arxiv.org/abs/2605.10039); abstract only)
- No context, full context and selective context gave no measurable difference in correctness for Claude Code or Codex. Selective context did reduce some wasted work. [M] ([study](https://arxiv.org/abs/2607.27250); 17 tasks, too small to detect a 10-point effect)

**The gap:** Van Clief's question remains open. We found no controlled test or replication of ICM, and none measuring output quality when rules and working files are mixed or kept apart.

## 7. Number of rules

**Established for text**

- The best models followed 68% of 500 simple instructions given at once. [M] ([IFScale](https://arxiv.org/abs/2507.11538); 2025 models)
- The chance of meeting every constraint falls much faster than the chance of meeting each one. Even the strongest model fell below half at seven. [M] ([study](https://arxiv.org/abs/2608.12426); generated text, designed as a stress test)

**For coding agents**

- Pass rates stayed at 59% to 67% from 0 to 50 rules. [M] ([study](https://arxiv.org/abs/2604.11088); one model, 58 tasks per condition) This measured solved tasks, not whether rules were followed.
- In real projects, 54.4% of the instructions checked were always followed and 37.3% never were. [M] ([study](https://arxiv.org/abs/2611.13709); many had very few relevant commits)

**The gap:** we found no controlled curve of rule count against rule compliance for coding agents.

## 8. Mixed-strength teams

**The inconsistency in the scaling study.** The [paper](https://arxiv.org/abs/2512.08296) gives the same score, 0.42, to a weaker Claude orchestrator with stronger Claude workers in both places. The all-strong baseline differs: 0.32 in Figure 4, but 0.43 implied by Table 12. The "Anthropic exception" exists only against the lower baseline. The parts we read do not explain the difference, so do not rely on the exception.

**Contested:** which role deserves the strong model?

| Evidence | Finding |
|---|---|
| [Manager and worker](https://arxiv.org/abs/2603.26458), SWE-bench Lite | A strong manager with a weak worker matched a strong solo agent, 62% to 60%. A weak manager with a weak worker did worse than the worker alone |
| [Coding teams](https://arxiv.org/abs/2610.17471), ProgramBench | Under a strong lead, cheap planners helped, cheap implementers hurt, and cheap verifiers made little difference |
| [AgentCARD](https://arxiv.org/abs/2606.20629), five benchmarks | The role that matters most depends on the domain. Swapping the same two models between roles could turn a gain into a loss |
| [Scaling study](https://arxiv.org/abs/2512.08296), web browsing | Strong workers mattered more than a strong orchestrator |

All are [M].

**The gap:** we found no test of model strength in the **auditor** seat within a full loop, with the orchestrator and worker held fixed.

## 9. Work that is not code

- Splitting a credit-memo review among three agents caught more defects on some models but raised more false alarms, at 2.2 to 2.4 times the tokens. [M] ([study](https://arxiv.org/abs/2610.27488); short synthetic memos)
- For README files, one agent matched a team's wording quality with 86% fewer tokens. The team's structure was more consistent, and a light human-guided plan gave the best overall result. [M] ([study](https://arxiv.org/abs/2606.30524))
- Independent review also improved visual work. [M] ([study](https://arxiv.org/abs/2610.34577))
- The best system scored 65 out of 100 on long professional projects. [M] ([DeliverBench](https://arxiv.org/abs/2611.03412); abstract only, and it does not compare team designs)

**The gap:** we found no test of planning, auditing and takeover on long writing or research projects.

## Tests ORMOD could run

Sizes are starting points. A small pilot should set the final number.

### A. Cross-vendor takeover

- **Question:** does a different vendor continue as well as the same one?
- **Method:** stop a worker at a fixed point and freeze the project. Compare the same vendor against another, each with the ORMOD files and with the repository alone.
- **Measure:** hidden tests passed, total tokens and cost, repeated work, and rules broken.
- **Start with:** 10 tasks, two vendors in both directions, three runs each: 240 takeover runs.
- **Blocked by:** at the last check, none of the four command-line tools was on this machine's path.

### B. The full loop at equal budget

- **Question:** does the audit loop beat one agent allowed to spend the same amount?
- **Method:** compare one agent, one agent told to keep checking until the budget is gone, worker plus auditor, and the full loop. Fix the money limit, not only the tokens.
- **Measure:** hidden tests, false findings, correct work damaged, and cost per solved task.
- **Include:** planted false findings, with and without the right to dispute.
- **Can start with Claude alone.**

### C. Which handoff fields matter

- **Question:** what can a report leave out?
- **Method:** same frozen projects as A. Remove one field at a time.
- **Measure:** as in A.
- **Can start with Claude alone,** and is the cheapest of the three.

**Measure cost carefully.** Counting tokens without cache pricing reversed the result for three of six models in one study, and a finding from one task set failed to repeat on another. [M] ([study](https://arxiv.org/abs/2612.15434)) Use billed cost, vary the run order, and use more than one task set.

## What this suggests for the template

These are suggestions [I]. Nothing in the template has been changed.

| Part | Evidence says | Suggestion |
|---|---|---|
| Solo as the default | Strongly supported | Keep |
| Auditor sees the task and changes before the report | Supported | Keep |
| Auditor runs the proof | Supported, and possibly the main reason audits work | Keep |
| `REPORT.md` | Failure evidence is especially useful to a successor | Add a "Tried and failed" section |
| Repair by a stronger model | A weak model's full history can hold back a strong one | Give it the brief, the audit and the files, not the earlier session |
| Second auditor from another vendor | Mixed, and depends on direction | Do not present it as a sure gain |
| Strong worker by default | Supported on ProgramBench, contested elsewhere | Keep, and test per project |
