# Related work: cost of agent memory, 2026 literature

Notes written 2026-10-26 from abstracts, proceedings pages and web-search
summaries. arXiv is not reachable from the research sessions, so none of
these were read in full; every entry says what was checked. Verify numbers
against the primary text before citing them in the paper.

## What the paper must position against

The proposal (October 2026) said nobody had measured what memory designs
cost. That is no longer safe. Three strands of 2026 work sit next to ours.

### 1. Context management and compression for tool-using agents

- **Less Context, Better Agents** (Lodha, Pahlavikhah Varnosfaderani,
  Chakraborty, Mithal; Microsoft; arXiv:2606.10209v1, 8 June 2026). *Read in
  full 2026-10-28.* GPT-5 with 21 MCP tools on a 50-task Dynamics 365 hotel
  expense itemisation benchmark, five runs per configuration, a GPT-4.1 user
  model held constant across the context configurations. C2 full history:
  71.0% complete itemisation, 1,480,996 tokens over the benchmark (99.8%
  input), 14.56 h. C3 last-5 tool pairs: 79.0%, 535,274 tokens (-63.9%),
  5.39 h. C4 last-5 plus a one-call summary of each evicted batch (window
  3): 91.6%, 553,374 tokens (+3.4% over C3), 5.79 h. Their summariser is
  charged, as ours is, but costs 3.4% of tokens against 35 to 40% of our
  summarised design's dollars (our planner prompts are small; summariser
  output is priced 5x input). Sensitivity: N=10 buys under 1 point for 53%
  more tokens; W above 3 buys nothing. Failure taxonomy (Table 5) is the
  key mechanism: under full history 34 of 73 non-completions are stale-state
  references (the agent acts on a superseded form snapshot); pruning cuts
  these to 6 of 53 but triples premature termination (9 to 18); the summary
  cuts that to 3. Cross-model on Claude Sonnet 4.5 without a user model:
  88.0 / 92.0 / 94.5%, 3,562K / 2,161K / 2,235K tokens, same ordering.
  Differences from ours: one horizon, totals not curves, no grounding
  check, and tool outputs that go stale. The last explains our opposite
  sign at the short horizon better than horizon alone: in our family the
  documents are immutable, so full history never acts on stale state and is
  the most accurate design; in theirs full history loses accuracy as well
  as tokens. Cite for: the direct full-history vs window vs summary
  comparison, the stale-state mechanism, the summariser-overhead contrast.
- **TokenPilot** (Xu, Xue et al.; arXiv:2606.17016, June 2026). Argues that
  pruning and eviction change the prompt layout and break prefix caching, so
  text sparsity trades against cache continuity. Ingestion-aware compaction
  plus lifecycle-aware eviction; 56 to 87% cost reductions on PinchBench and
  Claw-Eval. *Checked: abstract.* Relevant to us because our dollar figures
  come from list prices on uncached tokens; a cache-aware cost model would
  change the ranking of designs that rewrite the prefix (summarised,
  task_state) against ones that append (full_history).
- **Context as a Tool** (Liu et al.; arXiv:2512.22087, listed as Findings of
  ACL 2026) and **Active Context Compression** (Verma; arXiv:2601.07190):
  agent-controlled compression, where the model decides when to fold history.
  *Checked: abstracts and secondary descriptions.* Our `note` tool plus the
  task_state design is a minimal version of agent-controlled state; the
  finding that Sonnet rarely writes notes unless the design forces it
  belongs in the discussion.
- **LLM Agents Are Latent Context Managers** (Xu, Li, Zhang; arXiv:2606.30005)
  exposes per-block size, age and access metadata to the model (VISTA) and
  reports large gains under context pressure on LOCA-Bench. *Checked:
  abstract.*
- **Plans Fade Fast: Why Context Management Is Load-Bearing for LLM Agents**
  (Mehta, Datta; Snowflake; arXiv:2606.22953v2, 12 October 2026; COLM 2026
  Workshop on Context Beyond the Window; v1 was titled "Plans Don't
  Persist"). *Read in full 2026-10-28.* Replay pairing: run the same
  action-observation trajectory with and without an early plan exchange and
  compare pre-action hidden states. On Llama-3.1-70B in ALFWorld (80 tasks)
  the contrast is 0.453 at the first action after the plan and 0.110 at the
  second, a 4.1x decrease (5.6x on 8B); a layer-32 probe predicts the later
  contrast on held-out tasks (R^2 0.847 vs 0.575 step-only). Reasoning
  traces re-derive the plan and contaminate the stripped condition; Qwen3
  shows a different pattern. The compression stress test (Appendix B, 30
  tasks x 5 runs, descriptive, aggregate archive only): 56.7% run success
  with full history, 22.0% under naive eviction (system prompt + four recent
  messages), 20.7% with the plan pinned, 24.7% with probe-gated reminders.
  The authors state the 34.7-point gap cannot be attributed to plan removal
  (naive eviction also drops observations and actions and uses a different
  budget). Operational lesson: context policies should preserve broader
  task state (goal, constraints, recent observations, important tool
  results, unresolved subgoals), not plans alone. Correction to earlier
  notes and draft: the 34.7 points came from this stress test, not from the
  probes. Cite for: the fading-dependence measurement, the stress-test
  numbers as descriptive, and the "preserve task state" conclusion, which
  is what our task-state design implements.
- **Stable Geometry with Divergent Task Evidence** (Wang, Luo et al.;
  arXiv:2609.27332, September 2026). Matching the embedding geometry of a
  history does not preserve task evidence; evidence-aware selection raises
  next-action retention from 0.31 to 0.69 at equal block counts, 21.4% fewer
  tokens at comparable reward. *Checked: abstract.* Also **Toward Reliable
  Context Compression** (arXiv:2608.06503, execution instability under
  compression) and **When Can Agents Forget Their Reasoning?**
  (arXiv:2609.29875), both unread.

### 2. Cost-aware evaluation of agents

- **Beyond Success Rate** (Kassianik, Nelson, Singer; arXiv:2607.15263v3,
  27 July 2026). *Read in full 2026-10-28.* Inspect harness, ReAct agent with
  auto-compaction at 90% of the context window (provider-native, falling
  back to summary-based), on Cybench (39 offensive challenges, 3 epochs) and
  Splunk BOTS v1 (31 scored defensive questions). Per-sample cost caps;
  a sample over the cap is a failure. Figure 1: success against a
  per-sample cost budget, a challenge counting as solved at budget x only
  if its spend was at most x; Figures 4 and 5 draw the same against
  cumulative tokens (input, output, cached, reasoning). Cost split into
  model inference (provider ledger) and priced tool calls; cost per solved
  sample ($/solve) reported; refusals counted as failures. Lower-budget
  points come from replaying completed traces under a retrospective $0.80
  cap, which they describe as descriptive replay rather than new runs, with
  paired bootstrap intervals over task ids. Findings: offence scales with
  spend (Opus 4.8 +18.8 points above the cap), defence does not (DeepSeek
  v4 Flash $2.10 to $4.20: +0.9 points); tool volume is not a proxy for
  defensive score; model names alone are insufficient operating-point
  identifiers. Our curve is the same construction applied to memory
  designs; because our loop stops at the answer and nothing is spent after
  it, our replay is exact rather than descriptive. Their compaction is a
  fifth design we do not evaluate. Cite for: the curve construction on both
  axes, the replay equivalence, refusals as failures, operating points over
  rankings.
- **MemGUI-Bench** (Liu, Zhao, Liang, ..., Liu; Zhejiang, Nankai, CUHK, SJTU,
  vivo; arXiv:2602.06075v3, 27 August 2026). *Read in full 2026-10-28 (main
  body).* 128 mobile GUI tasks across 26 apps (89.8% memory-intensive,
  average 36 golden steps), 11 agents on Gemini 2.5 Pro backbones, pass@1
  and pass@3, staged LLM-as-judge (MemGUI-Eval). RQ6 (Table 5) is the
  cost-relevant result: re-scoring under a tokens-per-episode cap,
  Agent-S2 (41,760 tokens/step, explicit long-term memory) falls from 49.2%
  to 0.0% pass@3; M3A (12,960 tokens/step) degrades from 47.7% to 21.9% at
  31% of Agent-S2's tokens; lightweight end-to-end models (3,700 to 5,800
  tokens/step) are unchanged because they never exceed the cap.
  Sophisticated memory architectures consume 4.4 to 5.9x the baseline's
  tokens. Also: removing short-term memory collapses M3A from 32.5% to 2.5%
  (RQ2); long-term memory adds 21.9 points pass@3 (RQ5); five failure modes
  led by partial and process memory hallucination. No per-source
  attribution, no grounding check, one budget point rather than a curve.
  Cite for: budget-capped success collapsing for the most token-hungry
  memory design, and the token-per-step contrast.
- **Verifiable Memory** (Sun, Wang, Li, Chen; arXiv:2608.03137, August 2026).
  RL-trained unified memory controller; reports success at controlled
  online-token budgets across five benchmarks, counting all input and output
  tokens including repeated prompt content. *Checked: abstract.* Same
  accounting convention as ours (every prompt token every call).
- **Token Economics for LLM Agents** (Chen et al.; arXiv:2605.09104, May
  2026). A survey that treats tokens as an economic primitive at single-agent,
  multi-agent and ecosystem levels; one automated review calls it a
  reorganisation of prior work. *Checked: abstract, GitHub repository.*
  Useful for framing, not for results. **How Do AI Agents Spend Your Money?**
  (arXiv:2604.22750) predicts token consumption in agentic coding; unread.
- The OpenChamber survey of 3,283 memory papers (blog post, 25 October 2026)
  is secondary and should not be cited for numbers; the claim that cost
  reporting is rare must be re-derived or dropped.

### 3. Memory architectures evaluated on token efficiency

- **Agentic Context Engineering** (Zhang, Hu, ..., Zou, Olukotun; Stanford,
  SambaNova, UC Berkeley; ICLR 2026; arXiv:2510.04618v3, 29 March 2026).
  *Read in full 2026-10-28.* Contexts as evolving playbooks of itemised
  bullets (generator, reflector, curator) with incremental delta updates and
  grow-and-refine de-duplication, for offline (system prompt) and online
  (agent memory) adaptation across episodes. Names two failure modes of
  prior context adaptation: *brevity bias* (optimisers converge on short
  generic prompts) and *context collapse* (monolithic LLM rewriting erodes
  detail; Figure 2: a Dynamic Cheatsheet context on AppWorld went from
  18,282 tokens at 66.7 accuracy to 122 tokens at 57.1 in one step, below
  the 63.7 baseline). Results: +10.6% on agents (AppWorld), +8.6% on
  finance; matches the top AppWorld leaderboard agent with DeepSeek-V3.1.
  Cost: 82.3% lower adaptation latency and 75.1% fewer rollouts than GEPA;
  at evaluation ACE uses more raw input tokens but 91.8% are served from
  prompt cache, an 82.6% reduction in billed input cost (Section 4.7).
  Scope difference: ACE's memory is cross-episode strategy, not the
  within-episode transcript we study; its collapse is of an accumulated
  playbook under full rewriting. Our summarised design is the simplest
  monolithic rewriter; the failure we see is a cousin of collapse (the
  rewrite keeps ids but drops whether they were read). Cite for: the two
  failure-mode names with the collapse example, delta updates as the
  remedy, and the cache-reuse figure alongside TokenPilot for the point
  that list prices without caching penalise prefix rewriting.
- **MemAgent** (Yu et al.; ICLR 2026 oral; arXiv:2507.02259). RL-trained
  chunk-and-overwrite memory, 8K training context extrapolating to 3.5M-token
  QA with under 5% loss. *Checked: proceedings page.* Different setting
  (reading long documents, not tool use), but the canonical fixed-size
  overwritten memory.
- **SimpleMem** (Liu, Yao et al.; arXiv:2601.02553, listed as ICML 2026).
  Structured compression plus intent-aware retrieval; claims 26.4% F1 gain on
  LoCoMo with up to 30x fewer inference tokens. *Checked: abstract, README.*
- **Remember the Decision, Not the Description** (Zou et al.;
  arXiv:2605.10870). Rate-distortion view: judge memory by the loss in
  decision quality, not descriptive fidelity; a budgeted method (DeMem) with
  fixed slots. *Checked: abstract.* The theoretical statement of what our
  curves measure empirically.
- **Adaptive Memory Admission Control** (Zhang et al.; Workday;
  arXiv:2603.04549; ICLR 2026 MemAgents workshop). Scores candidate memories
  on five factors before admission; LoCoMo F1 0.583 at 31% lower latency.
  *Checked: abstract.*
- Venues: ICLR 2026 MemAgents workshop (27 April 2026; accepted list on the
  ICLR virtual site, partially seen), NeurIPS 2026 PALM and AgenticOS
  workshops (December 2026; accepted lists not yet found). These define the
  community; the paper should cite the workshops' existence and two or three
  of their papers once the lists are available.

## Gap statement, rewritten

Cost-aware evaluation of agents now exists (Beyond Success Rate,
MemGUI-Bench, Verifiable Memory), and context compression for tool-using
agents is an active area with at least one direct comparison of full history
against windowed and summarised context (Less Context, Better Agents). What
these do not do, and what this pilot does:

1. **Attribute prompt tokens to their source.** No paper found reports what
   share of each call's prompt is system, task, the agent's own turns, raw
   tool output, summary, retrieved chunks or state. Ours does, per call, and
   charges a design's auxiliary calls (the summariser) to the design.
2. **Hold grounding constant.** Cheaper designs are compared at equal answer
   accuracy, but none check that the answer is still supported by documents
   the agent read. Our citation guard makes groundedness a separate,
   reported dimension; in the 4-hop pilot it accounted for 6 of 7 failures.
3. **Vary the horizon within one controlled family.** The sign of the
   compression effect flips between our 4-hop and long tasks on the same
   planner, prompt, tools and grader. Less Context, Better Agents reports
   one horizon; MemGUI-Bench one benchmark. The crossover is the finding a
   practitioner needs to choose a design.

Claims to avoid: "first to measure the cost of memory" (false), "compression
always saves tokens" (false at short horizons on our data), "retrieval beats
summarisation" (not separable with 40 tasks and one seed).

## Still to do

- ~~Read the full text of Less Context, Better Agents and Beyond Success
  Rate~~ done 2026-10-28 (PDFs supplied); entries above updated. ACE,
  MemGUI-Bench and Plans Fade Fast also read in full the same day; the
  Mehta and Datta figure was corrected (stress test, not probes) and the
  paper's related work revised.
- Pull the MemAgents accepted list and the PALM/AgenticOS lists when posted.
- Decide whether to add a cache-aware cost column (TokenPilot's point); the
  harness already records cache read and write tokens per call.
