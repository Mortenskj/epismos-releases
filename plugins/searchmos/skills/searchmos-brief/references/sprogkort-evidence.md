# Sprogkort: evidence and what is not proven (2026-10-03)

The sprogkort ("language map") is a candidate method. **It is not tested as a whole.**

Status 2026-10-05: the map in the brief prompt was tested on one case (stage 2: ADOPTED, fragile; stage 3 on ChatGPT web search: T1 3/3 vs 1/3, n = 3). The in-research map in `searchmos` showed no detectable effect and was removed. The test files and full results are not part of this package.

Labels:
- **OWN TEST:** run in this project.
- **R:** reported by a deep research pass on 2026-10-03; I did not re-open the source myself.
- **INFERENCE:** my reasoning.

## The problem (own tests)
- **OWN TEST** (n = 3 per arm, Claude researchers, the user's methane/dairy case):
  - With 0.4.1, the Dutch soil-oxidation track was never found, and 1 of 12 target-runs succeeded.
  - All runs found other Wageningen work, mostly in English. The researchers stayed on the "biofilter" terms.
- **OWN TEST.** The generic rule "search in the language with its own terms" (v042c) also found 1 of 12. It added a few Dutch sources and a language line, but missed the targets.
  - INFERENCE: the model does not know the decisive native terms, so an instruction to use them does not help.
- **OWN TEST, phase 0.** Two AI-optimisation topics showed no language gap: Chinese labs publish in English, and Zhihu/CSDN were not reachable.
  - INFERENCE: the gap is topic-dependent, and largest for applied, regulatory and local-practice topics.

## Why harvest from documents and not translate (R)
- **Non-English evidence lowers accuracy.** XBCP (2026) reports −16 to −23 pp accuracy for LLMs when the evidence is not in English.
- **Query expansion needs domain knowledge.** Abe et al., SIGIR 2025: LLM query expansion degrades when the model lacks domain knowledge. INFERENCE: generating native terms from memory is weakest exactly where they matter.
- **Objective search strategies work.** Hausner et al. derive search terms from known relevant documents, with a reported sensitivity of about 96–97%. This is the template for "harvest from opened documents".
- **The gain depends on the field.** Amano et al. 2021: non-English studies matter in conservation evidence. Nussbaumer-Streit et al. 2020: excluding non-English studies changed 0% of Cochrane review conclusions. So the value is domain-dependent; hence the trigger.
- **Hosts add English searches on their own.** Peec AI reports that ChatGPT adds English fan-out queries even for non-English prompts. INFERENCE: native strings must be given verbatim.
- **Map in the prompt, not an attached file.** Vendor docs show no evidence that attached files steer search queries. This is UNVERIFIED either way.

## Single observation
- One search with the native report title found WUR Rapport 1472 at once.
- **This is not a test of the method,** because the string came from knowing the target.

## Stage 1 result (2026-10-04)
- **OWN TEST.** 5 of 5 brief runs put the Dutch community, T1's title and the WUR repository into the map without any Dutch hint, and opened T2's project report. No strings were fabricated. T3 was not reached.
- **This measures the map, not the research answer.** The first Dutch query used jargon that was not shown to be harvested.

## What is not proven
- **Whether the scan reaches the right community and the harvest reaches the right terms** without prior knowledge. This is the strongest falsifier, and stage 1 above tested it on one case only.
- **Whether deep research tools actually run the given strings,** and whether that improves recall.
- **The trigger and the caps** are heuristics: all discovery triggers the scan; at most 3 languages, each with at least 2 findings; at most 8 strings; about 20 searches.
- **The residual risk:** seeds come only from what an English or user-language scan reaches. A community with no English footprint is missed.
