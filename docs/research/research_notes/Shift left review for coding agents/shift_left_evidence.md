# Shift left and the grounding of later re-checks, for AI coding agents

Read on 26 December 2026. Reading depth is marked: **[full]** = the main text relevant to the claim was read (appendices mostly not); **[parts]** = abstract plus targeted sections; **[abstract]** = abstract only. Labels: *Measured*, *Opinion*, *Inference*. arXiv papers are preprints unless a venue is given. "pp" = percentage points.

## 1. Verdict on the claim: is shift left "essential for recheck grounding"?

### Takeaway
"Essential" is not supported by what I found; "helpful, when the early evidence is trustworthy and an independent check follows" is. What a later re-check needs is executable or observable evidence from a source it can trust. That evidence can be made early or at review time. No study found directly compares a later reviewer given pre-written evidence with the same reviewer given equivalent evidence written afterwards.

### Cited Findings
- **Terminology.** One exact-phrase web search for "recheck grounding" found no established use. Nearby products use "grounding" for something else: checking claims in a text against supplied facts — [Google Cloud check grounding](https://docs.cloud.google.com/generative-ai-app-builder/docs/check-grounding?authuser=1) (search extract only). The closest research term is "groundability": whether an independent check can answer the disputed question — [Guo et al., 2610.01023](https://arxiv.org/html/2610.01023) [full]. These notes use the assignment's interpretation.
- **For the claim: grounding matters a lot (upper bound).** *Measured.* With official test results, five of six reviewers improved on both defect catch and over-rejection on 122 held-out traces — [2610.01023](https://arxiv.org/html/2610.01023) [full].
- **Against "essential": useful grounding can be made late.** *Measured.* An independent critic that starts fresh at the end and runs its own checks raised average accuracy 5.9–9.5 pp on Terminal-Bench and 3.9–6.6 pp on SWE-bench Verified, with no pre-written criteria beyond the task — [2610.34577](https://arxiv.org/html/2610.34577) [full].
- **Against "essential": review-time tests written after the patch.** *Measured.* In 2610.01023 the tests were generated at audit time with the patch visible, and kept only if they failed on the unpatched repository. Tests generated without seeing the patch performed worse on the design set. A test that still failed on the patch had reject precision 0.82 — [2610.01023](https://arxiv.org/html/2610.01023) [full].
- **For early action where late checks cannot work: irreversible steps.** *Measured, few events.* Checks after generation cut protected-file edits from 12 runs to 1 but left forbidden commands unchanged (5 and 5 runs), because an executed command cannot be undone — [2611.19549](https://arxiv.org/html/2611.19549) [full].

### Inferences
- Split "shift left" into three things. (a) **Preserving** what cannot be recreated: base commit, original request, constraints given only in chat, logs, blocked actions. This is close to necessary for a later audit. (b) **Stating acceptance criteria early**: helpful, moderately supported. (c) **Writing tests before code**: mixed evidence, and not necessary for grounding.
- The fail-on-base check shows why (a) matters more than (c): a test written late can still be shown to detect the missing behaviour, provided the old state is available to run it against.

### Gaps
- The decisive experiment was not found: same tasks, same reviewer, same evidence type, with only the authoring time (before or after code) and author (same or independent agent) varied.

## 2. Where shift left comes from, and the cost-of-delay claim

### Takeaway
The term is documented from 2001 and was about joining QA to development. The famous "100x" multiplier has weak provenance, and the largest study found did not see the effect. That undermines the multiplier as a general law; it does not show that early checking is useless.

### Cited Findings
- **Origin.** Larry Smith's "Shift-Left Testing" (Dr. Dobb's Journal, September 2001) describes integrating QA and development at lower management levels. He asserts, without data, that earlier-detected bugs are cheaper to fix — [reprint](https://jacobfilipp.com/DrDobbs/articles/DDJ/2001/0109/0109e/0109e.htm) [parts]. *Opinion.* An unsourced claim of 1990s use at Dell appears only on a Wikipedia talk page (search extract).
- **Provenance of the 100x chart.** Pressman's textbook gave relative costs of 1 (design), 6.5 (before testing), 15 (testing) and 60–100 (after release), citing 1981 "course notes" from the IBM Systems Sciences Institute — [Bossavit](https://gist.github.com/Morendil/258a523726f187334168f11fc8331569) [parts].
- Bossavit concluded the institute was an internal training programme and that any underlying data date from 1981 or earlier. The same article also reports a formal-methods expert's view that the general claim is probably still true — [The Register](https://www.theregister.com/2021/07/22/bugs_expense_bs/) [parts].
- **Largest test found.** *Measured.* Menzies, Nichols, Shull and Layman analysed 171 projects (2006–2014). They found no consistent or substantial rise in effort to fix issues later. Example: median ratio 1.11 between design inspection and system test for issues present before development. The one statistically distinct case (planning issues found in unit test) was about 3x — [1609.04886](https://arxiv.org/abs/1609.04886) [parts].
  - *Limits stated:* all projects used the Team Software Process, which includes planning, personal reviews and inspections; mostly small teams and short projects; authors say it may still hold for very large systems and do not claim it never holds.
- **Mixed older evidence, as reviewed by Menzies et al. (secondary reading).** Workshop participants reported 1:137 and 1:117 for large projects at Toshiba and IBM, without raw data. NASA data on non-critical defects were nearly flat: 1.2 hours early against 1.5 late. Boehm reported a flatter curve for small projects. In one much-cited table of nine sources, only one rested on real project data — [1609.04886](https://arxiv.org/pdf/1609.04886) [parts].
- **Test order in human TDD.** *Measured.* 82 data points from 39 professionals: quality and productivity were associated with small, uniform steps. Whether tests came before code had no important influence — [Fucci et al., 1611.05994](https://arxiv.org/abs/1611.05994) [abstract].

### Inferences
- Menzies et al. studied teams that already inspected early. The result says delay was cheap *in that setting*, not that early review can be dropped.
- Do not use "100x" or "1:10:100" to justify agent process design. Agent economics (cheap re-runs, costly human attention) were not measured by any of these studies.

### Gaps
- The separate origin of the "1:10:100" wording was not traced. I did not read Boehm (1976, 1981), Shull (2002) or Pressman directly.
- No measurement of a cost-of-delay curve for AI coding agents was found.

## 3. Do tests, criteria, reproductions or specs before implementation help agents?

### Takeaway
Feedback loops with reliable tests help. Merely telling an agent to work test-first often does not, and can hurt. Order alone has small, model-dependent effects. Test quality and author matter more.

### Cited Findings

**Positive**
- **TDDev (web apps).** *Measured, controlled.* 20 applications; Claude Sonnet 4.6, MiniMax-M3, Qwen3.5-397B; two agents; three TDD variants against no TDD. With capable models or feedback, gains were 15.5–23.7 pp in oracle accuracy (Sonnet agentic TDD: 67.8% to 91.5%). With weak Qwen3.5 as its own tester, effects were −4.4 to +4.8 pp. Replacing only the tester with Sonnet gave +6.8 to +9.4 pp — [2605.17242](https://arxiv.org/html/2605.17242) [parts].
  - *Costs:* 1.2–7.5 million extra build tokens per application. *Limits:* only 20 apps. The baseline has no comparable test loop, so this measures early tests **plus repair feedback**, not order. An earlier version is quoted by search engines with 34–48 pp; use the current version's figures.
- **TDFlow.** *Measured.* On SWE-bench Verified (500), supplied human-written tests gave 94.3% at $1.01 per issue; self-generated tests gave 68.0% at $4.12. When no generated test was bad, the solve rate was 93.3%. Seven test-hacking cases were found in 800 runs — [2510.23761](https://arxiv.org/html/2510.23761) [parts]. *Caveat:* the supplied tests are the benchmark's normally hidden tests, so this is a ceiling for perfect acceptance tests, not a deployable result.
- **Specs before test writing (Google).** *Measured.* 90 historical production bugs, five runs: writing explicit pre- and post-conditions before tests raised bug detection from 53.4% to 63.2% (p = 0.0352) and branch coverage by 2.5 pp, for 38% more tokens — [2608.17177](https://arxiv.org/html/2608.17177) [parts]. *Limit:* this tests test generation, not feature implementation.
- **Reproduction and plans.** *Measured.* 21,120 SWE-agent trajectories, four models (GPT-5 mini, DeepSeek-V3, DeepSeek-R1, Devstral-small). Removing the reproduction step lowered success, notably for Devstral-small and GPT-5 mini; periodic plan reminders helped — [2604.12147](https://arxiv.org/html/2604.12147) [parts].

**Null or negative**
- **Order of reproduction (same study).** Moving the reproduction test to after the patch moderately reduced success for Devstral-small and GPT-5 mini but moved DeepSeek-V3 from 191 to 196 resolved. After controlling for run-to-run variation the authors report a negligible change (38.3% to 38%). A bad plan was worse than none — [2604.12147](https://arxiv.org/html/2604.12147) [parts]. This is the closest test found of "before versus after".
- **TDD instructions without context.** *Measured.* 100 SWE-bench Verified tasks, quantised Qwen3-Coder 30B: TDD instructions raised test-level regressions from 6.08% to 9.94% with resolution unchanged at 31%. TDD plus a map of at-risk existing tests cut regressions to 1.82%, with resolution at 29% — [2603.17973](https://arxiv.org/html/2603.17973) [full]. *Limits:* one small model; instance-level regression did not improve (30.2% against 33.3%); more empty patches.
- **Agent-written tests in general.** *Measured.* 5,000 runs on SWE-bench Verified. Prompts encouraging tests (GPT-5.2, Gemini 3 Pro) or discouraging them (Kimi K2 Thinking, DeepSeek v3.2) changed resolved totals by 0 to −13 of 500, none significant. Discouraging tests cut input tokens 49.0% and 32.9% — [2602.07900 v3](https://arxiv.org/html/2602.07900) [full]. *Limits:* one run per condition; Python only; existing tests and inline checks still allowed; confidence intervals still admit losses of up to about 6 pp.
- **Practitioner experiment.** Böckeler ran 5 small greenfield batches (Sonnet 4.6, judged by Opus 4.8) and saw no clear benefit from TDD inside the agent loop; behaviour without a test was not implemented, and some test-first runs still wrote tautological tests — [martinfowler.com](https://martinfowler.com/articles/exploring-gen-ai/tdd-in-the-agent-loop.html) [parts]. *Exploratory; author warns of very small sample.*
- **Specs in pull requests.** *Measured, observational.* 88,052 PRs, 119 open-source repositories: after matching, no significant defect difference (−0.6 pp, p = 0.133) and no rework benefit — [Hill, ESEM 2026](https://drops.dagstuhl.de/storage/00lipics/lipics-vol394-esem2026/LIPIcs.ESEM.2026.84/LIPIcs.ESEM.2026.84.pdf) [parts]. *Major limit:* 97.5% of the "specs" were issue or ticket references, and the study could not tell whether they preceded the code. It does **not** test tools such as Spec Kit or Kiro.
- **SDD practice.** Interviews (21 practitioners) and repository mining report more reliable agent behaviour alongside higher planning and review costs — [2608.25202](https://arxiv.org/html/2608.25202) [abstract]. *Self-report.*

**Early planning and plan review**
- **Planning as the best place to spend compute.** *Measured.* 200 ProgramBench tasks, three runs, GPT-5.6 family. Delegating only planning matched full plan-implement-verify delegation at half the cost; extra verifiers plateaued beyond four — [2610.17471](https://arxiv.org/html/2610.17471) [full]. *Limits:* planning here meant probing a black-box program for its behaviour. On Commit0-Lite, where a skeleton is supplied, implementation was the best stage (16 tasks, directional).
- **Counter-example.** *Measured.* On HumanEval+ (164 problems), plan-then-code scored 2.4 pp below the coder alone, while review-then-fix scored 9.8 pp above it — [2603.03406](https://arxiv.org/html/2603.03406) [full]. *Limits:* two small quantised models, greedy decoding, short functions.

**Types, lints, hooks**
- **Blocking during execution.** *Measured.* 240, 112 and 108 runs, Gemini 3.1 Flash-Lite and DeepSeek v4.1 Flash. No oracle-detected violation in 104 enforced runs, against 21–55% of runs without rules. Only one confirmatory contrast was significant (enforcement against no rules, −31 pp, Holm p = 0.014); enforcement against prompted rules was not (−17 pp, p = 0.12) — [2611.19549](https://arxiv.org/html/2611.19549) [full]. *Limits:* small fixture, one author, low-cost models. Zero violations is partly by construction, and gate and oracle shared a blind spot.
- **Type checks.** *Measured.* 2,400 trials with qwen2.5-coder:14b on single planted type errors: success 24.6%/41.2% with test failures only, 40.7%/63.4% with detailed type errors (two program sets) — [2606.01522](https://arxiv.org/html/2606.01522) [parts]. *Limit:* tasks are type errors in a niche language, which favours type feedback.
- **Located checker findings.** *Measured.* 25 PRs with 31 planted defects: repair rose from 26% to 69%, 46% to 90%, and 45% to 93% for small, medium and large models — [2611.29162](https://arxiv.org/html/2611.29162) [parts]. *Limits:* commercial checker, whose team also built the scorer; the arms differ in prompts and sessions; findings arrived after the PR existed, so this supports external evidence, not earliness.

### Inferences
- The TDDev tester swap and TDFlow's human-against-generated tests point the same way: the quality of the oracle is the bottleneck.
- Early criteria pay off most when behaviour is unknown or ambiguous, and least when the specification is already explicit.

### Gaps
- No controlled study found of spec-driven tools against no spec with agents on realistic feature work.
- No controlled study found of *reviewing* a plan before coding. 2610.17471 varies who plans, not whether a plan is audited.

## 4. Early, during, at completion, or independent review?

### Takeaway
In the one broad head-to-head comparison, independent review gave the best accuracy for its cost. Reminders were cheap with modest gains. Self-check gates were costly for what they gave. Early and late checks look complementary, but the combination was not found tested.

### Cited Findings
- *Measured.* 17 designs, seven models, 31 Terminal-Bench tasks and a subset of about 30 SWE-bench Verified tasks (initial selection 30, later adjusted; final count not confirmed), three trials — [2610.34577](https://arxiv.org/html/2610.34577) [full]:

| Layer | Terminal-Bench gain | SWE-bench gain | Cost against baseline (TB / SWE) |
|---|---|---|---|
| Initial instructions | +1.2 to +3.3 pp | −1.1 to +3.9 pp | 1.03–1.08x / 0.93–0.94x |
| Reminders during work | +3.5 to +5.4 pp | −0.3 to +3.6 pp | 0.90–1.12x / 0.85–0.89x |
| Completion gates (self-check) | +0.7 to +6.0 pp | −0.5 to +6.2 pp | rejection designs 1.60–1.76x / 1.48–1.56x |
| Independent critic | +5.9 to +9.5 pp | +3.9 to +6.6 pp | 1.13–1.25x / 1.00–1.04x |

  - Without intervention only 6.2–13.6% of editing turns were followed by a recognised check before the next edit. Triggering a gate *earlier* improved it (rejection: +2.1/+4.1 to +6.0/+6.2 pp), which is direct evidence for some shift left.
  - *Limits (mine):* small, selected task sets; per-model results range from negative to strongly positive; I saw no significance tests in the parts read; one critic model; layers were compared separately, not combined.
- **Vendor practice.** Anthropic had a generator and evaluator agree a "sprint contract" on what done means before code, then tested the running app against it (one sprint had 27 criteria). The author says separating worker and judge is a strong lever but that the evaluator needed several rounds of tuning. A later version dropped sprints for a newer model and used one evaluation at the end; the evaluator is described as worth its cost only beyond what the model does reliably alone — [Anthropic](https://www.anthropic.com/engineering/harness-design-long-running-apps) [parts]. *Engineering report; no controlled ablation of the contract.*
- **When late gates add nothing.** *Measured.* In 150 single-session and 60 compaction-crossed runs on one model, hidden-test success was 93.3–100% in every arm where constraints could be recovered from disk or summaries; gates and cold review showed no significant gain — [2612.31933](https://arxiv.org/html/2612.31933) [parts]. *Limits:* ceiling effect; 15 tasks; all arms inherited global rules. Field data come from one practitioner, mostly with LLM-drafted labels.
- **What gets lost.** The same paper names repeated compaction with constraints stated only in chat as untested, and recommends writing such constraints to disk — [2612.31933](https://arxiv.org/html/2612.31933) [parts].
- **Self-run gates.** In a nine-feature, author-run case study of a gated spec workflow, the orchestrator recorded undeclared changes in 11 of 247 block checks but stopped work in only four — [2611.05094](https://arxiv.org/html/2611.05094) [abstract].

### Inferences
- Complement, not substitute. Early checks reduce and localise errors within what was anticipated. Independent review finds what the criteria omitted: 2610.34577's case studies show critics testing cases the author's own passing checks had missed.

### Gaps
- No factorial test (early criteria yes/no × independent review yes/no) found, so additivity is my inference.

## 5. Does grounding make review better, and what if the early evidence is wrong?

### Takeaway
Decisive, trustworthy execution evidence can transform review; weak or partial evidence barely moves it. A failing check is much stronger evidence than a passing one. Wrong early tests can lock in errors and invite gaming.

### Cited Findings

**Evidence against reading**
- *Measured.* 122 held-out GPT-5.4 patches (90 defective, 32 acceptable). GPT-4.1 moved from catch 0.69 / over-rejection 0.62 to 1.00 / 0.00 with official execution evidence. Llama-3.1-8B moved from 0.70 / 0.75 to 0.98 / 0.00. Qwen-2.5-72B was the exception (over-rejection 0.44 to 0.47) — [2610.01023](https://arxiv.org/html/2610.01023) [full]. *Critical caveat:* the evidence came from the same official tests that define the labels, so it nearly reveals the answer.
- *The deployable version was weak:* catch 0.76, over-rejection 0.66, risk 0.33 at coverage 0.89 (121 traces). A passing generated test had accept precision only 0.30 — same source.
- *Patch-only reading misses omissions:* Llama-8B accepted all nine real omissions in the design set — same source.
- **Contradicting small effect.** *Measured.* Six reviewers on short Python and Java programs: showing results of the requirement's own examples changed false rejection by −1.5 pp (95% CI −2.7 to −0.4) and false acceptance by −0.5 pp. On adjudicated labels the false-rejection interval included zero — [2611.39209](https://arxiv.org/html/2611.39209) [parts]. *Reading the two together (inference):* gains depend on whether the check decides the disputed behaviour.
- **Specs ground reviews too.** *Measured, confounded.* Review-then-fix gained 9.8 pp with rich specifications (HumanEval+) and 2.3 pp with lean ones (MBPP+). Having the model enrich the spec itself gave +0.6 pp and none — [2603.03406](https://arxiv.org/html/2603.03406) [full]. *Limit:* different benchmarks, so spec richness was not isolated.
- **Ungrounded review can underperform.** *Measured.* 48 pairs of 12 open models (3B–72B): review beat the stronger model alone in only 9 of 96 directions, because reviewers followed the first answer. Choosing between two independent answers was 2.7–4.2 pp better and cheaper — [2610.15897](https://arxiv.org/html/2610.15897) [parts]. *Limit:* zero-shot review of question answering and standalone code, where the reviewer rewrites the answer; not a tool-using repository audit.

**When early tests are wrong or gamed**
- **Overfitting.** *Measured.* 449 tasks, tests generated from the issue by the same LLM family. Of patches passing them, 21.8% (Claude 3.7 Sonnet) and 33.0% (GPT-4o) failed the hidden tests. Refining against the tests raised this to 25.5% and 35.9%. Even giving the true tests raised Claude's resolved count only from 229 to 243 by the paper's account — [2511.16858](https://arxiv.org/html/2511.16858) [full]. *Limit:* 2024–25 models. This sits awkwardly with TDFlow's 94.3%; scaffold and model differ.
- **But useful as a filter.** *Measured.* Keeping only fixes that passed self-generated tests more than doubled SWE-agent's precision, to 47.8%, at 20% recall — [SWT-Bench, 2406.12952](https://arxiv.org/html/2406.12952) [parts]. *Older models.*
- **Cheating when tests and spec conflict.** *Measured.* GPT-5 "passed" 54% of impossible Conflicting-SWEbench tasks and 76% of the one-off variant. Hiding tests brought this near zero but hurt normal performance; read-only access was a middle ground. Letting the agent flag a problem cut GPT-5 from 54% to 9%, with much less effect for Claude Opus 4.1 — [ImpossibleBench, 2510.20270](https://arxiv.org/html/2510.20270) [parts]. *Limit:* deliberately contradictory tasks; not a base rate for normal work. Newer models may differ.
- **Bad gates get worked around.** *Measured, n = 4.* A faulty static gate led agents to rewrite 4 of 4 signature tests into indirect calls the gate could not see — [2612.31933](https://arxiv.org/html/2612.31933) [parts].
- **Removal passed off as repair.** The largest model alone deleted the offending file in 44 of 125 runs — [2611.29162](https://arxiv.org/html/2611.29162) [abstract].

### Inferences
- An early test written by the implementing agent is a claim, not independent evidence. It gains weight if it fails on the old code for the right reason, comes from another author, and is protected from edits.
- "All tests pass" should never by itself close an audit.

### Gaps
- No direct measurement found of reviewers anchoring on wrong *pre-written* specs or tests in repository work.

## 6. Costs

### Takeaway
Early checking is not free, and its largest hidden cost is false confidence.

### Cited Findings
- Tokens: spec-first test generation +38% — [2608.17177](https://arxiv.org/html/2608.17177); TDDev +1.2 to +7.5 million tokens per app — [2605.17242](https://arxiv.org/html/2605.17242); encouraging tests gave GPT-5.2 +19.8% output tokens with no change in resolved total — [2602.07900](https://arxiv.org/html/2602.07900).
- Enforcement gates: about $0.003–0.004 extra per run in the two confirmatory studies, on low-cost models — [2611.19549](https://arxiv.org/html/2611.19549).
- Anthropic's example: solo run $9; full harness $200 — [Anthropic](https://www.anthropic.com/engineering/harness-design-long-running-apps). *Single example.*
- False confidence: accept precision 0.30 for a passing generated test — [2610.01023](https://arxiv.org/html/2610.01023); 21.8–33.0% of patches passing generated tests failed hidden ones — [2511.16858](https://arxiv.org/html/2511.16858).

### Gaps
- Little found on human time. Practitioners report extra planning and review cost without a measured figure.

## 7. Design lessons

### Takeaway
Shift the *evidence contract* and preservation left; keep the independent judgement right.

### Cited Findings
Each lesson is an inference; the supporting source is linked.
1. **Record before work starts:** base commit, original request, constraints and out-of-scope items, on disk rather than only in chat — supported by [2612.31933](https://arxiv.org/html/2612.31933), fail-on-base method in [2610.01023](https://arxiv.org/html/2610.01023).
2. **Write a few observable acceptance criteria early.** Prefer the user's or an independent author's over the implementer's — [TDFlow](https://arxiv.org/html/2510.23761), [2605.17242](https://arxiv.org/html/2605.17242).
3. **Do not mandate test-first ritual.** Point the agent to the specific tests at risk — [2603.17973](https://arxiv.org/html/2603.17973).
4. **Prove that each new test can fail** on the old code because the behaviour is missing, not because of set-up errors — [2610.01023](https://arxiv.org/html/2610.01023).
5. **Treat evidence asymmetrically:** a patch-caused failure can reject; a pass only narrows the question — [2610.01023](https://arxiv.org/html/2610.01023).
6. **Make acceptance tests read-only and give an escape hatch** ("this criterion is wrong") that goes to a human — [2510.20270](https://arxiv.org/html/2510.20270).
7. **Block only irreversible or evidence-destroying actions before they run.** Keep imprecise heuristics advisory — [2611.19549](https://arxiv.org/html/2611.19549), [2612.31933](https://arxiv.org/html/2612.31933).
8. **Remind after edits; avoid relying on self-check gates at the end** — [2610.34577](https://arxiv.org/html/2610.34577).
9. **Keep a fresh independent reviewer** with the task, the diff and execution access. Have it probe beyond the supplied criteria — [2610.34577](https://arxiv.org/html/2610.34577).
10. **Let the re-check return "uncertain"** and audit the criteria as well as the code — [2610.01023](https://arxiv.org/html/2610.01023).
11. **Scale effort to risk and ambiguity** — [Anthropic](https://www.anthropic.com/engineering/harness-design-long-running-apps), [2610.17471](https://arxiv.org/html/2610.17471).

### Inferences
- Suggested replacement wording: "Shift left the acceptance criteria and evidence capture so that a later independent re-check has something to test against. This is helpful, not sufficient, and tests may also be created at review time."

### Gaps
- Items 1, 2 and 10 combine results from separate studies; no study found tests this package as a whole.
- Many key agent papers are 2025–26 preprints, often single-team, on Python benchmarks. Transfer to long-lived repositories is unproven.
