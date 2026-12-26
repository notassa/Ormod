# Lauren Tan (poteto): attribution of the "review is 3/4 of the work" and "shift left" claims

Research date: 2026-12-26. Labels: **[P]** primary (Tan's own files, or a transcript of Tan speaking), **[S]** secondary, **[I]** my inference. Transcripts are third-party and probably machine-made. X refused automated reading (HTTP 402), so X posts are cited from search-result text or an unofficial archive, as marked.

## Has Lauren Tan said review/audit/verification is about 3/4 of development work?

### Takeaway
Not found in that form. The nearest match is a talk published 2026-11-14 in which Tan cites **another engineer, Cindy Sridharan**, saying 70% of **daily tokens** go to **verification**; Tan adds only that most of their own token usage goes there too. So the claim is distorted: different number, different unit (tokens, not work), different activity (agent verification, not human review), and a different originator.

### Cited Findings
- **[P] The probable origin.** AI Engineer talk "All Code Is Slop (Except Mine)", about 11:52-12:18. Tan describes a tweet by "Cindy", who six months earlier could not trust agents because of subtle merged bugs and now puts 70% of daily tokens into verification. Tan says this tracks with their own experience: "most of my token usage goes to verification". Tan gives no percentage of their own. — [transcript, SozAI](https://sozai.app/transcript/all-code-is-slop-lauren-tan-spacexsi/); [original video](https://www.youtube.com/watch?v=O_zcc6Xl12g&t=712s) (title and channel confirmed, video not watched); date 2026-11-14 from an [unofficial archive](https://poteto.fyi/en/interviews/all-code-is-slop-except-mine-lauren-tan-spacexsi/)
- **[P, read only as search-result text] The source of the number.** Cindy Sridharan (@copyconstruct): 70% of daily token spend goes to verifying patches and only about 20-30% to creating them. 2026-11-06 UTC (date computed from the post ID). — [X post](https://x.com/copyconstruct/status/2118529738532925725)
- **[P, same limitation]** Tan replied about 16 minutes later asking what verification process Sridharan uses. — [X post](https://x.com/poteto/status/2118533678167126314)
- **[S]** The conference's own talk page attributes 70% / 20-30% to Sridharan and says Tan also spends most tokens there. — [AI Engineer](https://ai.engineer/talks/O_zcc6Xl12g-all-code-is-slop-except-mine)
- **[S] The distortion is already visible elsewhere.** Ryan McCue (2026-12-08) recalls the talk as Tan saying about 70% of Tan's own tokens go to verification, then reports McCue's *own* logs at roughly **three quarters** (about 75% before an overhaul, 77% after, counting rework and loop overhead; direct verification alone was 59% then 69%). It also describes moving checks earlier. — [McCue](https://ryanmccue.ca/writing/most-of-my-tokens-go-to-verification/)
- **[P via unofficial archive]** "Loops You Can Trust" (X article, 2026-06-24): Tan calls verification the limiting step of software development. That is a bottleneck claim, not a share. — [archive](https://poteto.fyi/en/articles); [X original, not opened](https://x.com/poteto/status/2069824386283319343)
- **[P]** On *human review* Tan argues nearly the opposite of "3/4". In the same talk (2026-11-14), recurring corrections become deterministic checks until little is left to review; human review shrinks to looking at videos, screenshots, diagrams and formal-verification output; most product code no longer needs deep human review. — [transcript](https://sozai.app/transcript/all-code-is-slop-lauren-tan-spacexsi/)

### Inferences
- **[I]** The user's version most likely descends from the 70%-of-tokens passage, rounded up and with "tokens" turned into "work". McCue's post is a plausible route for "three quarters", since it holds Tan's name, "three quarters" and earlier checks on one page. That route is unproven.
- **[I]** Safe wording: "Cindy Sridharan reported spending 70% of daily tokens verifying patches; Lauren Tan cited this and said most of their own tokens also go to verification."
- **[I]** 70% is one engineer's self-report with no published method. Token share is not time, effort or cost share.
- **[I]** I found no sign that "3/4" refers to phases, steps or agents; see the pstack counts below.

### Gaps
- Tan's X timeline and replies could not be searched directly. An unindexed "3/4" post cannot be excluded.
- Full transcripts were searched for three recordings: the AI Engineer talk and two transcripts of an August 2026 session (probably the same session). The Matt Pocock (2026-10-03), Y Combinator (2026-11-14), Matt Palmer (2026-11-20) and Latent Space (2026-12-04) recordings were checked only through [archive summaries](https://poteto.fyi/en/interviews/). The archive says no percentage was given on Latent Space.

## Has Lauren Tan used "shift left", or described the same idea?

### Takeaway
The phrase was not found in any Tan material searched. The idea is clearly and repeatedly present in other words: prevent mistakes through architecture, types, lint and tests, rather than catch them in review.

### Cited Findings
- **Negative result:** no "shift left" or variant in any pstack text file (v0.15.51), the full transcripts above, or the archive's pages of Tan's articles, prompts and interview summaries. — [pstack](https://github.com/cursor/plugins/tree/main/pstack); [archive](https://poteto.fyi/en/articles)
- **[P] August 2026** (transcript posted 2026-08-28): enforcing invariants through a person reading code is described as a smell; each repeated comment should become a lint rule or CI failure, or the problem should be made impossible. Tan ranks codebase architecture and static analysis as hard enforcement, and rules, skills and Bugbot as soft. — [transcript, cho.sh](https://cho.sh/7D77B5)
- **[P via archive] 2026-06-24**, "Loops You Can Trust": catch defects at the cheapest stage, and let every stage stop the line, using Andy Grove's factory model. This is the closest conceptual equivalent to shift left. — [archive](https://poteto.fyi/en/articles)
- **[S] 2026-09-21 talk:** a five-layer order from strongest to weakest: architecture; static analysis; rules, Bugbot and skills; style guides and human review; and verification skills as separate evidence of correctness. — [redreamality, 2026-10-05](https://redreamality.com/blog/lauren-tan-poteto-trust-before-parallel/)
- **[P] 2026-11-14:** an "inverse pyramid" for where to spend time: deterministic layers first (API design, architecture, lint, types, compilers, tests), then runtime and formal verification, then a little prose. — [transcript](https://sozai.app/transcript/all-code-is-slop-lauren-tan-spacexsi/)

### Inferences
- **[I]** "Tan advocates a shift-left approach" is a fair *interpretation* if labelled as one. "Tan said shift left is essential" is not supported.
- **[I]** Nuance: Tan does not only move checks earlier. Runtime proof after the change stays central, so "earlier checks plus proof on the running artifact" is more accurate.

### Gaps
- Same X and recording limits as above.

## What do the pstack files say about verification, review, re-checking and grounding?

### Takeaway
pstack strongly requires evidence from real runs, independent verifiers and re-checking of stale verdicts. It states no 3/4 ratio, and my counts come nowhere near one.

### Cited Findings
All **[P]**, read 2026-12-26 on `main`; version 0.15.51, latest pstack commit 2026-12-04.
- **Proof:** check the real artifact, not proxies, self-reports or a successful compile; prefer a scripted check. Last changed 2026-11-16. — [principle-prove-it-works](https://github.com/cursor/plugins/blob/main/pstack/skills/principle-prove-it-works/SKILL.md)
- **Verification as bottleneck:** called "the slowest step in most agent work" because it usually waits on a human. No figure is given. Last changed 2026-11-29. — [guide 06](https://github.com/cursor/plugins/blob/main/pstack/docs/guide/06-verify-and-ship.md)
- **Grounded review findings:** adversaries must prove each finding by a run; the lead reruns the command and drops whatever does not reproduce. Last changed 2026-10-27. — [interrogate](https://github.com/cursor/plugins/blob/main/pstack/skills/interrogate/SKILL.md)
- **Re-checking:** one independent verifier per PR; before landing, confirm that an older verdict still describes the current patch. — [shipping playbook](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/playbooks/shipping.md)
- **Earliest effective fix:** for repeated mistakes try architecture, then types or lint, then tests, and docs last; prove each new check fails on a real past mistake. — [correct](https://github.com/cursor/plugins/blob/main/pstack/skills/correct/SKILL.md)
- **Structure over text:** turn a repeated instruction into a lint, flag, runtime check or script. — [principle-encode-lessons-in-structure](https://github.com/cursor/plugins/blob/main/pstack/skills/principle-encode-lessons-in-structure/SKILL.md)
- **Small checked units:** do not advance until the current unit is green; failing test before fix. — [principle-sequence-verifiable-units](https://github.com/cursor/plugins/blob/main/pstack/skills/principle-sequence-verifiable-units/SKILL.md)
- **Design before code:** types, signatures and module structure are sketched first. — [architect](https://github.com/cursor/plugins/blob/main/pstack/skills/architect/SKILL.md)
- **Grounding:** the feature playbook says to re-ground upstream-derived files against the source, and treats "inconclusive" as not a pass. — [feature playbook](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/playbooks/feature.md)
- **Claims labelled:** replies must give each claim evidence or mark it measured, inferred or guess. — [poteto-mode](https://github.com/cursor/plugins/blob/main/pstack/skills/poteto-mode/SKILL.md)

### Inferences
**[I] My own counts, not Tan's. Classification is a judgement call.**

| Unit | Review/verification | Total | Share |
|---|---|---|---|
| Principles under pstack's own "Verification" heading | 5 | 24 | 21% |
| Non-principle skills, strict (benchmark-checklist, blast-radius, interrogate, tdd, create/maintain verification, create/maintain formal verification) | 8 | 36 | 22% |
| Same, broad (adds no-comments, show-me-your-work, statechart) | 11 | 36 | 31% |
| Feature playbook steps (5 verify, 7 interrogate if contested) | 2 | 8 | 25% |
| Bug-fix playbook steps (4 verify; broad adds 1 reproduce, 5 failing repro first) | 1-3 | 6 | 17-50% |

- **[I]** Step counts do not measure effort, so they neither prove nor disprove a token or time share.
- **[I]** "Recheck grounding" is not a pstack term. It best matches interrogate's rerun rule and shipping's verdict re-check.

### Gaps
- Tan leads pstack, but I did not check authorship of each file line by line.

## Is the idea better attributed to somebody else?

### Takeaway
The number belongs to Cindy Sridharan. "Shift left" is a general engineering term that predates this; for coding agents, one explicit source is Greg Pstrucha.

### Cited Findings
- **[P, search-result text]** 70% of daily tokens on verifying patches: Cindy Sridharan, 2026-11-06. — [X post](https://x.com/copyconstruct/status/2118529738532925725)
- **[P]** Greg Pstrucha, "Shift more left with coding agents", 2026-01-18: explicitly applies the term to agents through strict codebases, local feedback and earlier review. — [gricha.dev](https://gricha.dev/blog/shift-more-left-with-coding-agents)
- **[P]** About three quarters of tokens on verification including rework, from one engineer's own logs: Ryan McCue, 2026-12-08. — [McCue](https://ryanmccue.ca/writing/most-of-my-tokens-go-to-verification/)

### Inferences
- **[I]** Cite separately: Sridharan for 70%, McCue for about 75% (one person's logs), Pstrucha for the explicit agent "shift left" wording, and Tan for deterministic-checks-first and runtime proof.

### Gaps
- I did not trace the historical origin of "shift left", and do not claim Pstrucha was first to apply it to agents.
