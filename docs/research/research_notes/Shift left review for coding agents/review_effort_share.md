# Share of development effort spent on review, audit, testing and verification (as of 26 December 2026)

Reading guide. Units are kept apart: **[TIME]** human working time, **[COST/EFFORT]** project cost or labour, **[TOKENS]**, **[STEPS]** agent actions or rounds, **[LATENCY]** elapsed calendar time (waiting included, so NOT effort). "Measured" means instrumented or logged; "self-reported" means survey. "Read" means the original was opened; items known only second-hand are marked.

## 1. Where does "three quarters" come from, and is about 75% supported?

### Takeaway
No source was found in which Lauren Tan says "3/4". The nearest traceable statement is **70% of daily tokens**, which she attributes to someone else ("Cindy") and says matches her own experience. It is an anecdote about tokens, not a measurement of work or time. No measured study found puts verification near 75% of human time. One 2002 industry paper gives 50-75% of development *cost*, as an assertion, for debugging, testing and verification combined.

### Cited Findings

**Origin of the claim**
- 70% [TOKENS], anecdotal, one person. In the AI Engineer talk "All Code Is Slop (Except Mine)" (video posted Nov 2026), at about 12:05, Tan cites "Cindy", who six months earlier could not trust agents and now spends 70% of daily tokens on verification; the notes say this matches Tan's own experience. Read as a third-party timestamped summary, not the audio. — [poteto.fyi talk notes](https://poteto.fyi/en/interviews/all-code-is-slop-except-mine-lauren-tan-spacexsi/); [video](https://www.youtube.com/watch?v=O_zcc6Xl12g)
- A search summary identified "Cindy" as Cindy Sridharan; her original post was not found. Another article credits the 70% to Tan *and Armin Ronacher*, with no link. The Ronacher attribution could not be confirmed. — [Stork.ai, 6 Dec 2026](https://www.stork.ai/blog/spacex-engineer-says-ai-agents-shipped-3000-prs)
- The same talk also says human code review has *shrunk* to looking at verification artifacts, as corrections become automated checks. The 70% is therefore machine verification, not human review. — [poteto.fyi talk notes](https://poteto.fyi/en/interviews/all-code-is-slop-except-mine-lauren-tan-spacexsi/)

**Scorecard against 75%**

| Figure | Unit and definition | Type | Verdict on 75% |
|---|---|---|---|
| 70% | [TOKENS] verification, one engineer | Anecdote | Near, tokens only |
| 59.4% | [TOKENS] Code Review stage, ChatDev | Measured, 30 tasks | Majority, below 75% |
| 50-75% | [COST] debugging + testing + verification | Expert assertion, 2002 | Upper end reaches 75% |
| 30-90% | [LABOUR] testing "by all parties" | Range cited to Beizer 1990 | Too wide to test the claim |
| about 50% | [TIME and COST] testing | Rule of thumb, 1970s | Below |
| 49.2% | [TIME] review as a share of coding + review only, 12 months after agents | Model estimate | Below |
| 53% of people | Share of respondents who review more than they create | Self-reported | Not a share of time |
| 27% | [TIME] bugfixing + testing + review, Microsoft | Self-reported | Contradicts |
| about 23% | [TIME] reviewing AI output + testing/debugging, AI allowed | Measured (screen recordings) | Contradicts |
| 16.6%; up to 39.3% | [STEPS] validation in single-agent runs | Measured | Contradicts |

Sources for each row are in the sections below.

### Inferences
- The defensible wording is: "Some practitioners report that around 70% of their agent *tokens* go to verification." "Audit/review is 3/4 of development work" is not supported as a statement about human time, project cost or agent steps in general.
- 75% can be reached only by (a) counting tokens in a workflow deliberately built around verification, or (b) using a broad cost definition that includes debugging and repair, and taking the top of an asserted range.

### Gaps
- No verbatim transcript of the 12:05 passage was read, and the original "Cindy" post was not found. No breakdown of what she counts as verification is available.

## 2. Before AI agents: measured time shares and the classic cost figures

### Takeaway
Time studies put code review at about 4-9% of the working week and the broad bundle (review + testing + debugging) at roughly a quarter to a third. The "half of cost is testing" figure is a 1970s rule of thumb, and where it was checked against instrumentation, developers overestimated their testing about twofold.

### Cited Findings

**Time studies**
- Microsoft, "Today was a Good Day" [TIME], self-reported, 5,928 responses, 2019: debugging/bugfixing 14% (74 min/day), testing 8% (41 min), reviewing code 5% (25 min), against coding 15% (84 min, which includes writing tests) and meetings 15%. Not a review vendor. — [Meyer et al., Table 2](https://discovery.ucl.ac.uk/10090507/1/Barr_Today%20was%20a%20Good%20Day.%20The%20Daily%20Life%20of%20Software%20Developers_AAM2.pdf)
- Microsoft, "Time Warp" [TIME], self-reported, survey of June-July 2024, 484 respondents (6,000 invited): coding about 11%, debugging about 9%, PR/code review about 5% of the actual week. Low response rate, one company. — [arXiv 2502.15287](https://arxiv.org/html/2502.15287v1)
- Google [TIME], **measured** from review-tool logs over five weeks from October 2016: mean 3.2 h/week reviewing, median 2.6 h. The paper contrasts this with 6.4 h/week *self-reported* in open source. — [Sadowski et al., ICSE-SEIP 2018](https://sback.it/publications/icse2018seip.pdf)
- 655 firms, Jellyfish data [TIME], imputed from GitHub/Jira/Calendar signals, before AI adoption: coding 40.8%, code review 17.7%, management 41.5%. The authors' survey of 100 engineers: 30.8% / 21.8% / 47.4%. Only three categories exist, so testing and debugging have no line of their own. — [Chen and Stratton, Harvard, version of 16 Dec 2026, Fig. 6A](https://fion.ac/jellyfish.pdf)
- IDE instrumentation [TIME], **measured**, 2,443 engineers, about 2.5 years, four IDEs: about 25% of time goes to engineering tests, while developers believe it is about 50%. Covers IDE activity only. Read via a research digest of the paper. — [Beller et al. digest](https://neverworkintheory.org/2021/09/12/developer-testing-in-the-ide.html)
- NASA Goddard Software Engineering Laboratory (programme began 1976) [EFFORT]: testing is 30% when hours are split by phase dates, but 23% when programmers report their actual activity weekly (design 21%, code 28%, other 27-28%). The same data gives different answers depending on definition. OCR quality is poor; the figures come from the chart. — [McGarry, NASA](https://ntrs.nasa.gov/api/citations/19830024086/downloads/19830024086.pdf)

**Classic cost figures and their provenance**
- Brooks 1975: 1/3 planning, 1/6 coding, 1/4 component test, 1/4 system test, so half the *schedule* is testing and debugging. Presented as his own scheduling rule of thumb; he adds that most projects he examined did spend half the actual schedule on testing, without publishing a dataset. — [Brooks, The Mythical Man-Month](https://web.eecs.umich.edu/~weimerw/2018-481/readings/mythical-man-month.pdf)
- Myers: about 50% of elapsed time and more than 50% of cost, described by the book itself as a rule of thumb already well known in 1979. — [The Art of Software Testing, 3rd ed.](https://user.ceng.metu.edu.tr/~e1451970/SQA/books/___The_Art_of_Software_Testing_3rd_Edition.pdf)
- Basili and Zelkowitz 1979: 30% analysis/design, 20% coding, 50% testing for large one-off systems. They call their industry cost numbers estimates, because little data was gathered, and say the profile differs by environment. — [Basili and Zelkowitz](https://www.cs.umd.edu/~mvz/pub/basili-zelkowitz-1979.pdf)
- NIST 2002: independent test groups account for about 20% of labour cost, while total testing by all parties ranges from 30 to 90%, cited to Beizer 1990. — [NIST Planning Report 02-3](https://www.nist.gov/document/report02-3pdf)
- **Closest classic match to 75%:** Hailpern and Santhanam (IBM Systems Journal, 2002) say debugging, testing and verification can range from 50 to 75% of total development cost in a typical commercial organisation. Read as quoted in the NIST report; the original was not opened. — [NIST Planning Report 02-3](https://www.nist.gov/document/report02-3pdf)
- NIST's "80 percent" is a trap: it is coding *plus* unit testing in the 1960s-70s, sourced to an unpublished 1995 master's thesis. It is not a verification share. — [NIST Planning Report 02-3](https://www.nist.gov/document/report02-3pdf)
- "Developers spend 50% of programming time finding and fixing bugs" (Cambridge Judge, 2013) was commissioned by Undo, which sells debugging tools; no methodology was found. Seen in search results, page not read in full. — [Cambridge Judge news page](https://www.jbs.cam.ac.uk/2013/research-by-cambridge-mbas-for-tech-firm-undo-finds-software-bugs-cost-the-industry-316-billion-a-year/)

### Inferences
- Own sum from Meyer et al.: bugfixing + testing + review = 27% of the workday. As a share of the development-heavy activities only (48% of the day) it is about 56%; against coding alone (15% vs 27%) it is about 64%. Changing the denominator moves the same data from 27% to 64%, still short of 75%.
- Google's 3.2 h is about 8% of a 40-hour week (own arithmetic; the paper does not give a percentage).
- Self-reports run high where both exist: testing about 50% believed vs 25% measured. Treat survey shares as likely upper estimates.

### Gaps
- Bossavit's book was not read. Searches show he disputes the cost-of-defect curve and the "IBM Systems Sciences Institute" chart; nothing found shows him tracing the 50% testing figure, so he should not be cited for that.
- No modern, audited dataset of testing or verification as a share of total project cost was found. ISBSG and World Quality Report shares were not obtained.

## 3. With AI assistants and agents: how far has human effort shifted?

### Takeaway
The shift toward review is real. The best evidence, a Harvard study of 655 firms, estimates review rising from about 34% to about 49% of coding-plus-review time after agents. The much larger multiples in circulation (+441%) are elapsed PR time, not effort.

### Cited Findings

**Effort or time**
- Chen and Stratton (Harvard job-market paper, 16 Dec 2026, not peer reviewed; 445M work events, 720,542 workers, 655 firms; staggered difference-in-differences plus a structural model) [TIME, **model-estimated**, not directly observed]: 12 months after agent adoption, coding labour -22.7% and review labour +43.4%. That is 14.9 points on a baseline review share of 34.3% of coding-plus-review time. Review productivity -7.0% (marginally insignificant). Data come from Jellyfish, an engineering-analytics vendor. — [paper](https://fion.ac/jellyfish.pdf)
- METR randomised trial [TIME], **measured** by labelling screen recordings at about 10-second resolution; experienced open-source developers, Feb-June 2025 tools; 74 valid recordings (44 AI-allowed, 30 not). Reviewing/cleaning AI output: about 9% of time (stated in text). Read off the chart: testing and debugging about 14% with AI vs about 18% without; active coding about 24% vs 36%. Tasks took 19% longer with AI. This predates widespread autonomous agents and excludes reviewing colleagues' PRs. — [arXiv 2507.09089, Fig. 6](https://arxiv.org/html/2507.09089)
- Sonar State of Code 2027 [self-reported split of creating vs reviewing code], n=1,026 AI-using developers and engineering managers, fieldwork September 2026: 53% now spend more time reviewing than creating, vs 18% who say that was so before AI. Respondents mostly creating fell from 67% to 34%. 48% say AI code takes more effort to review (38% the year before). The "before" figure is recalled. **Sonar sells code verification.** — [Sonar report PDF](https://www.sonarsource.com/developer-survey-report-2027.pdf)
- LeadDev, 377 engineers and leaders, November 2026, self-reported: 40% say a typical developer's review time is up at least 25%, 19% say up 50% or more; 45% name review capacity as the biggest delivery bottleneck. **Produced with CodeRabbit, which sells AI review.** — [LeadDev report](https://leaddev.com/wp-content/uploads/2026/11/FINALL-AI-Code-Review-Report-2026.pdf)
- DORA (Google): qualitative only. Time saved writing is often re-spent on auditing; no share of time is given. — [DORA insights](https://dora.dev/insights/balancing-ai-tensions/)

**Latency (not effort)**
- Chen and Stratton [LATENCY], measured: PR submission-to-merge +56.1% (+1.99 days) after agents; comments per PR +38.6%. Earlier press reports of +49% refer to an older version. — [paper](https://fion.ac/jellyfish.pdf)
- Faros 2026 [LATENCY], measured telemetry, 22,000 developers, 4,000 teams, lowest vs highest AI-adoption quarters: median time in PR review +441.5%, average +199.6%, median time to first review +156.6%; PRs merged with no review +31.3%. Correlational. **Faros sells engineering analytics.** — [Faros report](https://pages.faros.ai/hubfs/AI_Engineering_Report_2026_The_Acceleration_Whiplash_Faros.pdf)

**Do not use**
- "11.4 h/week reviewing AI code vs 9.8 h writing" circulates widely, attributed variously to Digital Applied, Harness and unnamed surveys. No primary source was found. — [example repeating it](https://byteiota.com/developers-spend-11-4-hours-week-reviewing-ai-code/)

### Inferences
- Harvard: 34.3% + 14.9 points = 49.2% of coding-plus-review time (own addition). If the management share stayed constant, review would be roughly 26-29% of the *whole* working week (own estimate from the paper's two baselines).
- METR: reviewing AI output (9%) + testing/debugging (about 14%) is about 23% with AI, vs about 18% for testing/debugging without it (own sum, chart readings).
- The Sonar 53% is a count of people and must not be quoted as 53% of time.

### Gaps
- No telemetry study was found that directly measures the full human verification share (review + testing + debugging) in agent-heavy teams in late 2026. The Stack Overflow survey and Google-internal data gave nothing usable on time share.

## 4. The agents themselves: tokens, steps, cost, wall time

### Takeaway
It depends on the harness. A multi-agent pipeline with a dedicated review loop spent 59.4% of tokens on review; single agents spend roughly 13-39% of steps on validation.

### Cited Findings
- ChatDev with GPT-5 [TOKENS], measured, 30 small tasks: Code Review 59.4% on average; initial Coding 8.6%; Design 2.4%; Testing 10.3% (only in the 12 tasks where it ran); Code Completion 26.8% (only 6 tasks). "Code Review" here includes the *modifying* of code, so it is review plus repair. One framework, one model; the authors call it preliminary. — [Tokenomics, arXiv 2601.14470](https://arxiv.org/html/2601.14470)
- OpenHands on SWE-bench Verified, Sonnet 4.5 runs, 500 problems [STEPS: share of rounds]: Validate 16.59%, Fix (includes debugging iterations) 33.53%, Explore 30.37%, Setup 9.98%, Closeout (includes final checks) 9.53%. — [Bai et al., arXiv 2604.22750, Table 1](https://arxiv.org/pdf/2604.22750v2)
- 19 agents, 9,374 trajectories, SWE-bench Verified [STEPS]: validation effort ranges from 0.1% to 39.3% by agent; strong agents 35-37% and weak agents 12-19%, whatever the task complexity. — [Mehtiyev and Assunção, arXiv 2604.02547](https://arxiv.org/pdf/2604.02547)
- About 400,000 Claude Code sessions, Oct 2025-Apr 2026 [share of SESSIONS by main purpose, not effort inside them]: writing 25%, fixing 26%, testing/orchestrating 5%; fixing fell from 33% to 19% over the window. Published by Anthropic, which sells the tool. — [Anthropic](https://www.anthropic.com/research/claude-code-expertise)

### Inferences
- The ChatDev stage averages have different denominators (30, 12 and 6 tasks), so 59.4% + 10.3% must not be added to make "70%".
- Fix + Validate + Closeout in Bai et al. is about 60% of rounds (own sum), but that counts the main code editing as verification, so it is not a fair verification share.

### Gaps
- No verification share of dollar *cost* or *wall time* was found as a stated number. Bai et al. plot cost by phase without giving percentages in the text. No breakdown was found for a production harness with a separate reviewer agent.

## 5. Does spending more on review improve results?

### Takeaway
Some validation clearly helps, but returns fall quickly. Repeating review without new evidence can make results worse. How the check is done (independent context, executable feedback) matters more than its share of the budget.

### Cited Findings

**More helps, up to a point**
- Across 19 agents, validation share of steps correlates with resolution rate (correlation +0.50, p<0.05). It is a correlation between agents, and one agent reached 78% with near-zero validation. — [arXiv 2604.02547](https://arxiv.org/pdf/2604.02547)
- Low review coverage and low participation were associated with up to two and five additional post-release defects per component (Qt, VTK, ITK). — [McIntosh et al., MSR 2014](https://rebels.cs.uwaterloo.ca/papers/msr2014_mcintosh.pdf). **Contested:** a replication adding Chrome found the effect unstable; models without review measures fitted as well or better. — [Krutauz et al., arXiv 2005.09217](https://arxiv.org/abs/2005.09217)

**Plateau**
- Repair loops with execution feedback: the first three to four iterations give most of the achievable gain (code generation, test generation, translation; low-cost models). — [arXiv 2607.05197](https://arxiv.org/pdf/2607.05197)
- Self-repair over seven models, up to five attempts: pass rates rose 4.9-17.1 points (HumanEval) and 16.0-30.0 points (MBPP), mostly in the first two rounds. — [arXiv 2604.10508](https://arxiv.org/pdf/2604.10508)
- Total token spend: accuracy often peaks at intermediate cost and saturates beyond it. — [arXiv 2604.22750](https://arxiv.org/pdf/2604.22750v2)

**Negative returns**
- LLM review, 30 artifacts with 150 injected errors: one pass in a separate context scored F1 0.376, vs 0.303 for multi-turn with Q&A and 0.263 for independent re-review. Extra rounds raised recall by 0.08 but added 62% more false positives. Small, single-author study. — [arXiv 2603.16244](https://arxiv.org/pdf/2603.16244)
- Reflection without external information gave near-zero gain on objective tasks and negative gain on subjective ones. Reasoning/evaluation tasks, not coding (Amazon authors). — [arXiv 2607.28908](https://arxiv.org/pdf/2607.28908)

### Inferences
- 75% should not be used as a target. The evidence favours a small number of independent, execution-grounded checks over a high fixed share of budget.

### Gaps
- No controlled experiment was found that varies the verification *share of budget* in coding agents and measures quality. No dose-response evidence exists here for anything near 75%.
- Rates such as "200 lines per hour" for human review were not verified.
