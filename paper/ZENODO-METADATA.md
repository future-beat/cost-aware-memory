# Zenodo metadata for the preprint

Resource type: Publication / Preprint

Title: Report the Bill: Success Against Token Budget for Four Agent Memory Designs

DOI: 10.5281/zenodo.25231129 (all versions; always resolves to the latest version). Version 1 has its own DOI, 10.5281/zenodo.25231130, kept here as history.

Creator: Abbaszadi, Hesam. Affiliation: Independent Researcher. ORCID: 0009-0004-5221-1974

Publication date: 2026-12-15

Licence: Creative Commons Attribution 4.0 International (CC BY 4.0)

Language: English

Copyright: Copyright (C) 2026 Hesam Abbaszadi.

Keywords (seven): agent memory; token budget; prompt caching; provenance; grounding; cost-aware evaluation; LLM agents

Related identifier: https://github.com/future-beat/cost-aware-memory, relation "is supplemented by", resource type Software

Version: v2 (2026-12-15)

Version note: Version 2: layout fix on the last page (Appendix B heading and Table 10); no change to text, numbers or results. The DOI printed in the paper now refers to all versions.

Programming language: Python

Development status: Active

Version description (one line): First public preprint, with per-solved-task costs, simulated cache-aware dollars, a split of citation failures and bootstrap intervals.

Abstract (plain text, 250 words):

Memory designs for tool-using LLM agents are usually compared on accuracy, with cost reported as a total. We instrument one planner loop so each model call records tokens, dollars and the source of each prompt span, and a citation guard counts a task as solved only if the answer is correct and every cited document was read. Four designs share planner, prompt, tools and grader on a synthetic record-lookup family: whole transcript, summarised transcript, retrieval over an external store, and task-state record. Two workloads (4-hop, 6-hop) differ in several factors. All costs are per solved task. On Claude Sonnet 5.5 the whole transcript uses the fewest tokens on the 4-hop workload. On the 6-hop workload the summarised transcript uses 12% fewer tokens (95% interval 2 to 19%) but 10% more list-price dollars, because it solves fewer tasks and pays for its summariser. On Claude Opus 5.5, which writes the notes task state relies on, task state uses 29% fewer tokens and 25% fewer list-price dollars than the whole transcript on ten tasks. A one-line rule restores the notes on Sonnet; worded to share a turn with the next tool call, it uses 10% and 13% fewer tokens than the whole transcript. With prompt caching, simulated from recorded traces, the dollar ranking reverses: the whole transcript is cheapest on both workloads and models, and the next cheapest costs 31 to 65% more. Of 32 guard rejections, 28 read the source and cited an extra unread document; 4 never opened the source.
