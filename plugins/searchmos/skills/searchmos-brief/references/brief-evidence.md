# How to brief a deep research tool: evidence (gathered 2026-10-02)

Three parallel research passes covered vendor docs, independent papers, and forums/practitioners. I then checked the load-bearing items myself by opening the source.

Labels:
- **V:** I opened the source myself and confirmed the item.
- **R:** reported by a research pass; I did not re-open it.
- **UNV:** the source would not open for checking.

## 1. Clarify before researching. **Strong.**
- **InteractComp** (arXiv 2510.24668, ICML 2026). V.
  - "the best model achieves only 13.73% accuracy" on ambiguous queries vs "71.50%" with complete context.
  - "forcing models to interact before answering produces dramatic gains (from 14% to 40%)".
- **DiscoBench** (arXiv 2606.27669, 2026, 11 frontier models incl. GPT-5.4, Opus 4.7, Gemini 3.1 Pro). V.
  - Pass rates by behaviour: SearchThenAsk 93.4%, DirectGuess 56.5%, SearchHeavyGuess 51.9%.
  - Searching more instead of asking was worse than guessing.
- **Ask Early, Ask Late, Ask Right** (arXiv 2605.07937, 2026). R.
  - Clarifying the goal loses almost all its value after about 10% of execution.
  - Clarifying inputs keeps its value until about 50%.
  - Models rarely ask in the right window.
- **Clarify-Then-Search** (KDD 2026, Baidu co-author). R. Modest gains: GPT-5.2 went from 19.4 to 26.5 with one question.
- **OpenAI DR cookbook** (25 Jun 2025, vendor). V.
  - The model "expects fully-formed prompts up front and will not ask for additional context".
  - ChatGPT runs a clarify step, then a rewrite step.
  - The clarifier asks the "3–6 most pivotal unknowns".

## 2. State the goal, scope, criteria and format. **Agreed by vendors; the effect size for deep research is untested.**
- **OpenAI rewriter rules** (V):
  - Maximize specificity.
  - Fill in unstated but necessary dimensions as open-ended.
  - Avoid unwarranted assumptions.
  - First person.
  - Tables.
  - Headers and formatting.
  - Language.
  - Sources.
- **ChatGPT help** (R): "clearly describes the question, desired outcome, and any relevant constraints". Use the Sites menu to restrict sources.
- **Google** (R, Mar 2025): "Simply express your end goal" and edit the plan.
- **Perplexity** (R): put hard constraints (dates, domains) in parameters rather than prose, and don't describe its tools.
- **What Prompts Don't Say** (CMU, arXiv 2505.13360). V for the abstract. Models infer unstated requirements correctly only 41.1% of the time by default, and underspecified prompts are 2x as likely to regress across model updates.
- **ResearchRubrics** (ICLR 2026, Scale AI). R.
  - The OpenAI, Gemini and Perplexity deep research tools all scored under 68% rubric compliance.
  - 45–50% of failures came from implicit reasoning, under 20% from retrieval.
  - This favours making implicit requirements explicit.

## 3. But keep the hard constraints few. **Strong in general LLM tasks; not measured for deep research.**
- **IFScale** (arXiv 2507.11538, NeurIPS 2025). V: "even the best frontier models only achieve 68% accuracy at the max density of 500 instructions". Bias towards earlier instructions.
- **CMU 2505.13360.** R from the body text: 85.0% with all 19 requirements together vs 98.7% when each is given alone.
- **AgentIF** (Tsinghua 2025). R: real agent instructions with about 12 constraints. The best model satisfied 59.8% of constraints, and fully satisfied the whole instruction 27.2% of the time.
- **Constraint Saturation** (arXiv 2608.12426). UNV: collapse beyond about 3–7 simultaneous constraints.
- **OpenAI GPT-5 guide** (R): "maximize context" prompts were "counterproductive"; contradictions waste reasoning.
- **Anthropic** (R): general instructions beat step-by-step plans; avoid "CRITICAL: MUST" wording.

## 4. "Be concise" can hurt factuality; cap the format instead. **Moderate.**
- **Giskard Phare** (30 Apr 2025). V: conciseness instructions "specifically degraded factual reliability across most models tested … 20% drop in hallucination resistance".
- **Vendors** (R): OpenAI says "Give clear and concrete length constraints". Perplexity says "If you want a list, say how long".
- **ResearchRubrics** (R): rubric scores reward length, so a length cap may lower a rubric score without lowering the facts.

## 5. Personas don't help factual accuracy. **Strong for QA, untested for deep research.**
- Zheng et al. (EMNLP Findings 2024). R.
- Wharton "Playing Pretend" (2025). R.

## 6. Bundled tasks and follow-up revisions. **Anecdotal to moderate.**
- **PlusAI** (Dec 2025, 10 informal ChatGPT DR experiments). R. The main failures were stale facts and one or two ignored constraints, and quality was worse with bundled tasks.
- **Multi-turn revision** (ACL 2026). R. Deep research agents regress on 16–27% of previously covered content when revising. Put requirements up front rather than correcting afterwards.

## 7. Forums. **Opinion, not tested.**
- Widely repeated advice:
  - Draft the deep research prompt with another chat (meta-prompting).
  - State the objective.
  - Constrain the time window, geography and source types.
  - Ask for tables.
  - Always check the citations.
- Common complaints:
  - Padded, verbose reports.
  - Ignored constraints.
  - Weak source vetting.
- Disagreement on detailed vs light prompts. Nobody reported an A/B test.

## 8. Tool state on 2026-10-02 (affects the test). **Mixed observation, cause unverified.**
- OpenAI community bug report: "Deep research runs to completion but performs zero web searches". It reported occurrence since 12 Sep 2026, on any prompt, 4 times out of 4.
- This matched two "0 søgninger" runs observed on 2026-10-01. Repeated zero-search observations make a product/runtime failure plausible, but the failing layer — tool execution, retrieval, UI/session state, citation/report persistence, or another layer — was not isolated. Whether prompt wording affects incidence also remains UNVERIFIED.
- Therefore the 2026-10-02 prompt test used ChatGPT chat with web search rather than Deep Research, to avoid confounding the prompt comparison with a possible host/runtime failure.
- Willison (Sep 2025, R) had already moved to GPT-5 Thinking with search.

## Gaps (no controlled study found)
- Whether recency windows or source requirements in the prompt change citation support.
- Whether user-written plans beat the agent's own planning.
- Whether giving the agent the success rubric improves the output.
- What a length cap does to deep research report quality.
- Which layer causes reported Deep Research "0 searches" failures, and whether any prompt wording changes their incidence.

## 9. Own test, 2026-10-02 (OWN TEST; the full results are not part of this package)
Setup: a real request (data sources for a stock-analysis tool), 3 arms × 3 runs, ChatGPT chat with web search at "Extra High". Pre-registered rule, blind Claude checkers per output and a blind coverage scorer.
- **A, raw question → B, the same question plus the 4 clarified needs:** coverage of the needs rose from 3.8/7 to 7.0/7; support of the claims checked was 0.93 vs 0.97. The clarifying step works (SUPPORTED, n = 3).
- **B → C, the old structured brief (Mål / Besvar / Krav / Kilder / Svarform + an 8-column table):** no detectable gain. Support 0.97 vs 0.97, coverage 7.0 vs 7.0, both at ceiling.
- **Post-hoc observations:**
  - All 3 B runs found a free official source of Nordic accounts (filings.xbrl.org), whose API the checkers verified as free. All 3 C runs missed it and concluded that free Nordic accounts were missing.
  - C took 14–19 minutes per run, against 3–4 for B.
  - C marked uncertainty far more often.
- **Likely cause (INFERENCE):** C's questions read the requirements as applying to each source, so a source covering only accounts was excluded. Vendor-oriented source and table wording may have added to that.
- Hence the 0.3.0 skill writes requirements against the whole solution, invites combinations, and keeps the format light.
- **Arm D (the revised skill's prompt), pre-registered addendum, n = 3:**
  - It found the free Nordic option in 3 of 3 runs. Support was 0.97, the same as B.
  - Coverage was 7.0 vs 6.5 for B, re-scored blind in the same batch. D stated the gaps and limits more clearly.
  - It ran 11–14 minutes, against 3–4 for B. ADOPTED by the pre-registered rule.
  - Bias: D was written after seeing the B/C results.
- Claim-support checks do not catch omissions. Coverage of the best option has to be checked separately.
