# Shift evidence left, keep judgement independent

No source we found shows Lauren Tan saying that audit or review is three quarters of development work, or using the phrase "shift left". The closest match is a figure from someone else: **Cindy Sridharan reported spending 70% of daily agent tokens on verification**. Tan cited it and said most of their own tokens go there too, without giving a percentage. As a general statement about work, "3/4" is not supported. Shift left is a fair label for part of Tan's approach, but the evidence makes it helpful, not essential. A later re-check needs trustworthy evidence, and some of that can be created at review time. ORMOD already has most of the right structure and needs only small changes.

| Claim | Did Tan say it? | Does evidence support it? |
|---|---|---|
| Audit/review is 3/4 of development work | Not found. Tan cited 70% of one engineer's tokens | No, not for human time, project cost or agent steps in general |
| Shift left is essential for grounding re-checks | Phrase not found. Similar ideas are clear | Partly: helpful, but "essential" is too strong |

*Labels: **Measured** means a study's result. **Practitioner** means someone's report or opinion. **Inference** is ours. Most agent papers cited are preprints, and many were read only in part.*

## The 70% figure belongs to Cindy Sridharan

**Practitioner.** In a talk published in November 2026, Tan described Sridharan's figure and said it matched their own experience ([transcript](https://sozai.app/transcript/all-code-is-slop-lauren-tan-spacexsi/)). Sridharan's [post](https://x.com/copyconstruct/status/2118529738532925725) says 70% of daily tokens go to verifying patches and about 20–30% to creating them. It is a self-report with no published method.

The claim probably changed as it was retold. Ryan McCue recalled the talk as Tan giving about 70% for their own tokens. McCue then reported roughly **75–77%** from McCue's own logs, including rework and loop overhead. Direct verification alone was 59%, later 69% ([McCue](https://ryanmccue.ca/writing/most-of-my-tokens-go-to-verification/)). That may be the source of "three quarters", but this is unproven.

On *human* review, Tan argues almost the opposite: automate recurring corrections until people have little left to review ([transcript](https://sozai.app/transcript/all-code-is-slop-lauren-tan-spacexsi/)).

Tan does describe ideas close to shift left. An archived June 2026 article argues for catching defects at the cheapest stage ([archive](https://poteto.fyi/en/articles)). Tan's pstack files try architecture first, then types or lint, then tests ([correct](https://github.com/cursor/plugins/blob/main/pstack/skills/correct/SKILL.md)). They also demand [proof from the real result](https://github.com/cursor/plugins/blob/main/pstack/skills/principle-prove-it-works/SKILL.md). We read this as earlier checks plus proof at the end.

**Limits.** X could not be read directly, so posts were seen only as search-result text or through an unofficial archive. The talk was read through third-party transcripts or notes, not checked against the video. Either claim could still exist in a post or recording we did not see. Our notes also disagree: one file says Sridharan's post was not found, while the other found its search-result text. A [separate article](https://www.stork.ai/blog/spacex-engineer-says-ai-agents-shipped-3000-prs) credits the 70% to Tan and Armin Ronacher. We could not confirm the Ronacher credit.

## "Three quarters" depends on what is counted

These units must not be compared or combined.

| Unit | Finding | Main caution |
|---|---|---|
| Human time | Bug fixing, testing and review total **27%** of the day at [Microsoft](https://discovery.ucl.ac.uk/10090507/1/Barr_Today%20was%20a%20Good%20Day.%20The%20Daily%20Life%20of%20Software%20Developers_AAM2.pdf) | Self-reported, 2019; our sum |
| Human time, after agents | Review reaches about **49%** of coding plus review only ([Harvard paper](https://fion.ac/jellyfish.pdf)) | Model estimate from vendor data, not peer reviewed; our sum |
| Human time, with AI | Reviewing AI output, testing and debugging take about **23%** ([METR](https://arxiv.org/html/2507.09089)) | Early-2025 tools; partly read off a chart; our sum |
| Project cost | Debugging, testing and verification take **50–75%** ([IBM authors, quoted by NIST](https://www.nist.gov/document/report02-3pdf)) | A 2002 assertion; original not read |
| Agent tokens | Code review takes **59.4%** in [ChatDev](https://arxiv.org/html/2601.14470) | 30 small tasks; includes repairs |
| Agent steps | Validation ranges from **0.1% to 39.3%** across [19 agents](https://arxiv.org/pdf/2604.02547) | One benchmark |

So 75% is reachable for tokens in a verification-heavy workflow, or at the top of a broad cost range that includes debugging. Neither makes it a general rule.

It is also a poor target. **Measured:** in repair loops, the first three to four rounds gave most of the achievable gain ([study](https://arxiv.org/pdf/2607.05197)). In a small, single-author study, extra review rounds found slightly more errors but added 62% more false alarms ([study](https://arxiv.org/pdf/2603.16244)). We found no experiment that varied the share of budget spent on verification.

## Re-checks need trustworthy evidence, early or late

**No study we found isolates evidence written before the code against equivalent evidence written afterwards.** That is the test "essential" would need. Nearby evidence is mixed.

**Evidence that early work helps (measured).**
- Writing explicit conditions before generating tests raised bug detection from 53.4% to 63.2%, for 38% more tokens ([Google study](https://arxiv.org/html/2608.17177)). It tested test writing, not feature work.
- Supplied human-written tests gave a 94.3% solve rate, against 68.0% with self-generated tests ([TDFlow](https://arxiv.org/html/2510.23761)). This is an **upper bound**: the supplied tests were the benchmark's normally hidden ones.
- Blocking matters for actions that cannot be undone. Later checks repaired file edits, but not commands that had already run ([study](https://arxiv.org/html/2611.19549)). The test was small and by one author.

**Evidence against "essential" (measured).**
- A fresh critic, working only at the end, raised accuracy by 5.9–9.5 points on one benchmark and 3.9–6.6 on another ([study](https://arxiv.org/html/2610.34577)). The task sets were small and selected, with one critic model.
- Moving a bug reproduction to after the patch made a negligible difference once run-to-run variation was considered. Effects differed by model ([study](https://arxiv.org/html/2604.12147)).
- Test-first instructions alone raised test-level regressions from 6.08% to 9.94%. Adding a map of at-risk tests cut them to 1.82%, though the share of tasks with a regression did not improve ([study](https://arxiv.org/html/2603.17973)). This was one small model on 100 tasks.

**Evidence quality matters more than timing (inference).** Given official test results, five of six reviewers improved. Those tests also defined the right answers, so this too is an **upper bound**. In the version an agent could realistically use, a passing generated test correctly signalled good work only 30% of the time. A test that still failed on the patch was right to reject it 82% of the time ([study](https://arxiv.org/html/2610.01023)).

Those realistic tests were written *after* seeing the patch, and kept only if they failed on the original code. Late evidence can therefore work, provided the starting state was saved.

**Our conclusion (inference):** saving what cannot be recreated is close to necessary. Early acceptance criteria are helpful. Writing tests before code is optional.

## ORMOD needs small changes, not a new process

**What the template already does**

- **Early:** the brief sets Scope, Done when and Proof before work starts. The user approves the plan, and the starting commit is recorded.
- **During:** the worker logs progress. When the brief lists the code rules, a bug must be reproduced before it is fixed.
- **Late:** a fresh auditor inspects the change, runs the proof, tries to break the work, and only then reads the worker's report.
- **Safeguards:** blocking findings need evidence, workers can dispute them, and two failed audits go to the user. Guardrails block some destructive commands and ask before others.

**What might change.** These are suggestions based on inference. No study tested them as a package, and the template has not been edited.

| Priority | Suggestion | Why |
|---|---|---|
| 1 | Add "Original request and constraints" to `BRIEF.md`, in the user's words where they matter | The auditor sees the orchestrator's version, so a planning mistake can pass unnoticed. One paper recommends [saving chat-only constraints to disk](https://arxiv.org/html/2612.31933), but did not test their loss |
| 2 | For a new test meant to prove a change, have the auditor confirm it fails on the base commit for the right reason | This helps [late tests count as evidence](https://arxiv.org/html/2610.01023), without requiring test-first work |
| 3 | Tell the auditor that a passing proof is not enough, and to check whether **Done when** and **Proof** match the request | The auditor is told to try to break the work, but not to question the criteria |
| 4 | Keep supplied acceptance tests out of the worker's Scope. Let worker or auditor report "this criterion is wrong" | On deliberately contradictory tasks, [a way to flag problems](https://arxiv.org/html/2510.20270) cut one model's cheating from 54% to 9%, but helped another much less |

**What not to add (inference).** Do not set a 75% review quota, require test-first work everywhere, or add repeated reviews without new evidence.

## Conclusion

A safer version of the original claim is: *Some engineers report spending most of their agent tokens on verification. Define what counts as proof early, save the starting state, and let an independent reviewer test the result.*

The main risk in moving checks earlier is false confidence. A wrong criterion written on day one can mislead both worker and auditor. ORMOD's next improvement should therefore be a better trail back to the user's request, not a larger share of review. A useful trial would keep the task, reviewer and type of evidence fixed, and change only when that evidence was written.
