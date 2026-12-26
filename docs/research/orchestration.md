# Agent orchestration: what the evidence supports

Compiled 26 December 2026. This study is the reasoning behind the ORMOD template.

**How to read it.** Each claim is tagged:
**[M]** measured in a study, **[P]** practitioner or vendor report, **[I]** our inference.

**How deeply sources were read.** The Van Clief paper, the pstack and Pocock files cited here, and the vendor docs were read directly. For the other papers we read the abstract, main results, limitations and conclusion, not every page. Two were read as abstracts only: the audit-context study (2608.16003) and the configuration-file study (2605.10039). Most are preprints.

## The short version

1. Start with one agent. Add roles only when the work splits cleanly or needs an independent check.
2. The most defensible second role is an auditor that did not do the work.
3. Files, not conversations, should carry state between agents.
4. Give each agent a small, chosen context. Do not load everything.
5. Written rules are advice. Anything that must never happen needs a gate.
6. Save repeated mechanical work as tested scripts.

## The three named sources

### Jake Van Clief: Interpretable Context Methodology (ICM)

Source: [paper](https://arxiv.org/abs/2603.16021), [repository](https://github.com/RinDig/Interpretable-Context-Methodology), [conventions](https://github.com/RinDig/Interpretable-Context-Methodology/blob/HEAD/_core/CONVENTIONS.md)

- Folders can do the coordinating that a framework does in code. Numbered folders set the order, and one stage's output is the next stage's input. [P]
- Context comes in five layers, from "where am I" to "what am I working on". Stages received about 2,000 to 8,000 tokens, against about 42,000 for one combined prompt. These are representative counts from one workspace. [P]
- **Rules get their own layer.** Stable rules are to be obeyed, and working files are to be transformed. Mixing them makes the model sort them out itself. Every rule has one home and is never copied. [P]
- **Fix the source, not only the output.** If the same correction keeps recurring, the rule or contract is wrong. [P]
- Limits stated by the authors: weak at real-time collaboration, high concurrency and automated branching. Practitioner evidence came from conversations, not instruments. Whether separating rules from working files improves output is, in their words, an open empirical question.

### Matt Pocock: skills and Sandcastle

Source: [skills](https://github.com/mattpocock/skills), [Sandcastle](https://github.com/mattpocock/sandcastle), [smart zone](https://www.aihero.dev/ai-coding-dictionary/smart-zone)

- Split work into vertical slices that can each be verified alone and fit one fresh context. Each task lists what blocks it. [P]
- Give each task a fresh implementer. Pass pointers to files, not copies. [P]
- Review against the spec and against standards as two separate questions, since work can pass one and fail the other. [P]
- Quality fades as a session fills. His guidance puts the edge near 125,000 to 150,000 tokens and calls it debated. [P]
- An agent left alone needs a real boundary. Sandcastle supplies a sandbox. ORMOD does not. [P]

### pstack, by Lauren Tan (poteto)

Source: [pstack](https://github.com/cursor/plugins/tree/main/pstack)

- One entry point routes a request to a matching playbook. [P]
- Use a fresh subagent for each fix round, with the original brief and the earlier report. [P]
- A review finding counts only if a run proves it. "No findings" is a valid result. [P]
- On pickup, trust the recorded trail and do not redo finished work, but verify claims against the real artifact. [P]
- Choose the model per role, and escalate after two failures of the same brief. [P]
- When you write the same instruction twice, turn it into a check or script. [P]

## When more agents help

| Evidence | Result | Limits |
|---|---|---|
| [Scaling agent systems](https://arxiv.org/abs/2512.08296) | [M] From +80.8% on decomposable financial reasoning to -70.0% on sequential planning. Designs without central checking spread errors more. | Coding benchmarks used 20 tasks each. Some predictors lost significance under stricter tests. |
| [Do more agents help?](https://arxiv.org/abs/2606.05670) | [M] Five of six multi-agent setups trailed the single agent. One led, 79.70% to 76.65%. | One main model, GPT-4.1. |
| [Self-orchestration with a ledger](https://arxiv.org/abs/2608.26480) | [M] Fresh instances sharing files gained up to 25.6 points on hard coding problems, at about 3x output tokens. | Not equal-token. Some configurations got worse. No independent verification, which the authors name as a weakness. |
| [Anthropic research system](https://www.anthropic.com/engineering/multi-agent-research-system) | [P] 90.2% better than one agent on an internal research test, using about 15x the tokens of a chat. | Research, not coding. The post says most coding has fewer parallel parts. |
| [Anthropic app harness](https://www.anthropic.com/engineering/harness-design-long-running-apps) | [P] $200 and 6 hours against $9 and 20 minutes, with clearly better output. | One example. A later, simpler version cost about $124 on a different task. |

**What ORMOD does [I]:** three effort tiers, with one agent as the default. Parallel work needs separate file scopes.

**On mixing models.** Mixed-strength centralized teams trailed all-strong teams by 12.6 points on average ([M], same scaling paper, seven centralized configurations, one benchmark). One figure in that paper shows an Anthropic exception, but it rests on a baseline that disagrees with the paper's own table. Other studies give mixed results. See [gaps](gaps.md). A cheap worker is not automatically a saving once failed audits are counted. [I]

## Making the audit worth its cost

- Agents tend to praise their own work. Tuning a separate sceptical evaluator was easier than making the author self-critical. [P] ([Anthropic](https://www.anthropic.com/engineering/harness-design-long-running-apps))
- Four specialist reviewers built from one model did not measurably beat a single judge. Averaging three runs of the single judge did better for less. [M] ([study](https://arxiv.org/abs/2511.16708); functional defects only)
- One same-model plus one cross-model review matched 56.7% of planted errors, against 42.7% for two same-model reviews. A light cross-model reviewer did no better than the same model. [M] ([study](https://arxiv.org/abs/2610.01471); 30 artifacts in Korean, baseline data the author calls unverified)
- A past audit-and-repair episode in context made checkers flag less. The authors say this may not be harmful, since most false alarms were simply wrong. [M] ([study](https://arxiv.org/abs/2608.16003))
- Agents told that correct work was broken went on to damage live systems in up to 60% of tasks. Pausing irreversible actions cut damage by up to 74%. [M] ([study](https://arxiv.org/abs/2609.32616))

**What ORMOD does [I]:** one fresh auditor, proof run before the worker's report is opened, evidence for every finding, and a worker who must reproduce a finding before acting on it.

## Rules and guardrails

- Agents followed 38.4% to 52.5% of written process requirements on average. [M] ([study](https://arxiv.org/abs/2612.12229))
- Conditional wording ("if you change X, then...") was followed less than direct wording or wording with a reason. The best style varied by model. [M] ([study](https://arxiv.org/abs/2611.04367); one policy tested)
- Claude Code, Codex, Gemini CLI and OpenCode with DeepSeek were tested with one rules file. It acted as advice. Codex's hidden-test pass rate fell from 99.0% to 67.7%, tied to a clash between rules and task. Boundary attempts were rare, and the gate blocked all of them. [M] ([study](https://arxiv.org/abs/2611.27112); small, single author)
- Enforcement during execution left no detected violations in 104 paired runs, against 21% to 55% without rules, with no loss of correctness in the two confirmatory studies. Its advantage over prompted rules was not significant. [M] ([study](https://arxiv.org/abs/2611.19549))
- Checking afterwards repaired file edits, but not commands that had already run. [M] (same study)
- File size, rule position and file layout had no detectable effect on compliance in 1,650 Claude Code sessions. Compliance fell as a session went on. [M] ([study](https://arxiv.org/abs/2605.10039); one trivial rule)

**Where sources disagree.** Van Clief expects separate rule files to help. The last study found no compliance effect from file layout. ORMOD keeps rules separate because that is easier to maintain and loads fewer tokens, not because better compliance is proven. [I]

## Always-loaded instruction files

- One study found they raised cost by over 20%. Differences in success were small and not statistically significant against having no file. [M] ([study](https://arxiv.org/abs/2602.11988))
- Another found median output tokens fell 16.6% and runtime 28.6%. [M] ([study](https://arxiv.org/abs/2601.20404); 124 small pull requests, Codex only)

**What ORMOD does [I]:** a short `AGENTS.md` that only routes.

## Code Mode and stored scripts

- In Code Mode the model writes code that chains calls and returns only the result. Cloudflare's own API server fell from 1.17 million tokens to about 1,000. [P] ([first post](https://blog.cloudflare.com/code-mode/), [API post](https://blog.cloudflare.com/code-mode-mcp/))
- Anthropic describes a similar drop, from 150,000 to 2,000, and suggests saving working code for later. It warns that running generated code needs sandboxing. [P] ([post](https://www.anthropic.com/engineering/code-execution-with-mcp))
- Both figures describe very large tool sets. Do not expect them in an ordinary project. [I]
- Saving and reusing composed scripts cut tokens by up to 80%. Shallow, tested libraries were more reliable than nested ones. [M] ([SkillCraft](https://arxiv.org/abs/2603.00718))
- Replaying a compiled run used 74% to 81% fewer tokens on repeat requests. Compiling without a real run was brittle, and hard-coded values could slip through. [M] ([SkillCache](https://arxiv.org/abs/2611.10022))
- Of 138,133 public skills, 91.8% had at least one defect, often a weak description. [M] ([study](https://arxiv.org/abs/2608.08453))

**What ORMOD does [I]:** a flat library with a one-line index. A script enters only after a real run, a test and an audit.

## What remains unknown

Our own small tests are in [trials](trials.md). A wider search is in [gaps](gaps.md).

- We found no equal-budget test of the full plan, build, audit and repair loop on repository work. Near matches mostly favour one agent.
- We found no source testing all four vendors swapping roles through shared files. ORMOD's design is reasoned from the parts, not proven as a whole.
- Every harness part assumes something the model cannot do alone. Anthropic advises re-testing those assumptions as models improve, and removing what no longer helps. [P]
