# Long-horizon pilot against the 4-hop pilot (Sonnet 5.5)

Seed 0 only. A second seed and the pooled 80-task analysis are in
`../pilot-long-sonnet-pooled/pooled.md`; the window below replicates there.

Both grids: 40 tasks x 4 designs, one seed, one planner loop, one system
prompt, one tool set, one grader (bare figures accepted since commit 105fb43;
the 4-hop pilot was regraded, nothing changed). Long horizon: 6 hops
(customer, order, product, policy, regional addendum, service centre) with
15 orders on the target customer, so the ground-truth path has 20 documents.
Spend: US$10.07 (4-hop), US$20.36 (long), US$1.96 (20-run smoke at 10 orders,
`../smoke-long-sonnet-10orders/`).

## Per-design summary, side by side

| design | success 4-hop (2-3 orders) | success 6-hop (15 orders) | mean tokens 4-hop (2-3 orders) | mean tokens 6-hop (15 orders) | tokens/success 4-hop (2-3 orders) | tokens/success 6-hop (15 orders) | mean steps 4-hop (2-3 orders) | mean steps 6-hop (15 orders) | mean cost 4-hop (2-3 orders) | mean cost 6-hop (15 orders) |
|---|---|---|---|---|---|---|---|---|---|---|
| full_history | 0.95 | 1.00 | 24211 | 58198 | 25486 | 58198 | 7.5 | 10.2 | $0.055 | $0.128 |
| summarised | 0.95 | 0.88 | 27082 | 45552 | 28507 | 52060 | 7.9 | 10.3 | $0.074 | $0.125 |
| retrieval | 0.97 | 0.95 | 26920 | 54905 | 27610 | 57794 | 9.2 | 11.4 | $0.063 | $0.127 |
| task_state | 0.95 | 0.93 | 26189 | 56740 | 27567 | 61341 | 9.0 | 12.6 | $0.060 | $0.129 |


Tokens are totals over the run (every prompt token on every call, plus
output, plus the summariser's own calls for `summarised`). Dollars come from
`cam.pricing` list prices without caching.

## Success at fixed budgets

Fraction of the 40 tasks solved and grounded within the budget.

| budget (tokens) | full_history | summarised | retrieval | task_state |
|---|---|---|---|---|
| 4-hop, 20k | 0.23 | 0.05 | 0.30 | 0.20 |
| 4-hop, 25k | 0.47 | 0.30 | 0.60 | 0.72 |
| 4-hop, 30k | 0.90 | 0.75 | 0.72 | 0.88 |
| 4-hop, 40k | 0.95 | 0.95 | 0.88 | 0.90 |
| long, 40k | 0.00 | 0.03 | 0.30 | 0.03 |
| long, 45k | 0.05 | 0.42 | 0.47 | 0.20 |
| long, 50k | 0.12 | 0.82 | 0.68 | 0.42 |
| long, 55k | 0.30 | 0.88 | 0.72 | 0.57 |
| long, 60k | 0.53 | 0.88 | 0.80 | 0.57 |
| long, 70k | 0.97 | 0.88 | 0.85 | 0.82 |
| long, 100k | 1.00 | 0.88 | 0.88 | 0.88 |

| budget (USD) | full_history | summarised | retrieval | task_state |
|---|---|---|---|---|
| long, $0.10 | 0.03 | 0.00 | 0.45 | 0.15 |
| long, $0.12 | 0.28 | 0.30 | 0.70 | 0.53 |
| long, $0.14 | 0.82 | 0.82 | 0.80 | 0.57 |
| long, $0.16 | 1.00 | 0.88 | 0.85 | 0.82 |
| long, $0.20 | 1.00 | 0.88 | 0.88 | 0.88 |

![](compare_curves.png)

## Reading

1. **A crossover appears in tokens, not in dollars.** At 4 hops, full
   history is the cheapest design per solved task (25.5k tokens against 27.6
   to 28.5k) and leads the curve from about 29k tokens up. At 6 hops with 15
   orders, summarised solves tasks for 52k tokens against 58k for full
   history (22% fewer tokens per run, 11% fewer per success) and leads the
   curve between roughly 47k and 65k tokens; retrieval leads below 47k. Full
   history overtakes both from about 68k and is the only design to solve
   every task. In dollars the four designs are within 3% of each other at the
   long horizon (US$0.125 to 0.129 per run), because the summariser's output
   tokens are priced at 5x input and the compressing designs take 1 to 2.4
   more steps. The sign of the token effect flips with the horizon; the
   dollar effect does not appear at either.
2. **Compression costs accuracy at this horizon.** Success drops from 0.95
   to 0.88 (summarised), 0.97 to 0.95 (retrieval) and 0.95 to 0.93 (task
   state) while full history rises to 1.00. Of the 10 failures, 8 are
   citation-guard rejections of a correct value (the model cited a document
   it saw only in a search snippet or in its summary) and 2 are wrong values,
   both from retrieval: with 15 order records stubbed out after one turn and
   only the top-3 BM25 chunks pulled back, the agent re-read 7 to 8 orders
   twice, lost track of which was latest, and followed the wrong product to
   a service centre with a different claims window. That is the first
   content failure attributable to a memory design in either pilot.
3. **Where the tokens go.** Tool output is 70% of the full-history prompt at
   the long horizon (65% at 4 hops). Summarised replaces it with a summary
   that is 35% of its prompt plus the summariser's calls, which are 40% of
   its dollar cost. Retrieval and task state carry 13 to 14% of their prompt
   as stubs and 41 to 45% as the agent's own turns (the parallel read calls
   are verbose), and both re-read 4.4 to 5.8 documents per run.
4. **The model does not keep notes unless forced.** Across both horizons the
   agent wrote notes in well under one call per run under full history,
   summarised and task state, despite the shared system prompt asking for a
   note after every read. Task state therefore degenerates into a windowed
   transcript with re-reads (12.6 steps, the most of any design). Retrieval
   is the exception (0.9 note calls per run) because stubs appear after one
   turn. A design that depends on the agent's own notes needs either a
   stronger prompt or a forced note step; this pilot did not add one, to
   keep the planner identical across designs.
5. **Shortcuts shorten the chain.** Most runs skip the policy document
   (search for the policy id and region returns the addendum directly), so
   the realised chain is 5 reads plus the orders, not 6. Ground truth is
   unaffected; progress along the chain is under-counted for those runs.

## What the paper can claim

- Per-source attribution and a citation guard change the comparison: a
  design that looks 22% cheaper in tokens is level in dollars and 7 points
  less accurate, and most of its losses are groundedness, not values.
- The ranking of memory designs is horizon-dependent on the same planner,
  tools and grader; a single-horizon comparison (the norm in the 2026
  literature, see `../related-work.md`) can report either sign.
- Not claimable with 40 tasks and one seed: that retrieval beats
  summarisation or the reverse, or any effect under 5 points.

## Inspection tables

4-hop:

design        n  ok  grnd  steps  tokens  rereads  notes/run  maxctx  summ$%  stops
full_history  40 0.95 0.95    7.5   24211    0.00      0.00    7604    0.0  {'answered': 40}
retrieval     40 0.97 0.97    9.2   26920    2.45      1.62    7217    0.0  {'answered': 40}
summarised    40 0.95 0.95    7.9   27082    0.05      0.00    5045   37.4  {'answered': 40}
task_state    40 0.95 0.95    9.0   26189    2.60      0.00    5708    0.0  {'answered': 39, 'max_steps': 1}


Long:

design        n  ok  grnd  steps  tokens  rereads  notes/run  maxctx  summ$%  stops
full_history  40 1.00 1.00   10.2   58198    0.00      0.32   10252    0.0  {'answered': 40}
retrieval     40 0.95 0.95   11.4   54905    5.78      0.92   14632    0.0  {'answered': 40}
summarised    40 0.88 0.88   10.3   45552    0.00      0.16    7245   40.1  {'answered': 40}
task_state    40 0.93 0.93   12.6   56740    4.42      0.20    8370    0.0  {'answered': 40}


Columns: `rereads` = reads of an already-read document per run; `notes/run`
= note calls per run; `maxctx` = largest prompt sent, in tokens; `summ$%` =
share of the design's dollar cost spent on summariser calls.

## Note calls, corrected

The `notes/run` column above counts visible note spans per call, not note
tool calls. Note calls per run, from the call traces (self_note span ids;
the 4-hop retrieval grid was relabelled on 2026-11-05: its traces predated
the label fix and marked every kept tool result as a note; note results are
14 characters, tool outputs 157 or more, so the relabel is exact):

| design | 4-hop Sonnet | 4-hop Opus | long Sonnet | long Opus |
|---|---|---|---|---|
| full_history | 0.0 | 1.0 | 0.6 | 3.1 |
| summarised | 0.0 | 2.0 | 0.8 | 4.3 |
| retrieval | 0.4 | 3.9 | 1.6 | 6.7 |
| task_state | 0.0 | 2.7 | 1.2 | 5.4 |
