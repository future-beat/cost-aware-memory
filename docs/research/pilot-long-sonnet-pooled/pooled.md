# Long-horizon pilot, two task seeds pooled (Sonnet 5.5, 80 tasks x 4 designs)

Seed 1 (`../pilot-long-sonnet-s1/`, US$20.25) generates different
workspaces, customers and chains from seed 0 (`../pilot-long-sonnet/`,
US$20.36) under the same config otherwise (`configs/pilot-long-s1.yaml`).
This directory holds the pooled analysis (`runs.jsonl` is the concatenation;
`results.md`, plots and `failures.md` are recomputed over 320 runs).

## Per design, per seed and pooled

| design | success s0 | success s1 | pooled | tokens/success s0 | s1 | pooled | mean steps s0 | s1 | mean cost s0 | s1 |
|---|---|---|---|---|---|---|---|---|---|---|
| full_history | 1.00 | 0.95 | 0.97 | 58198 | 61636 | 59873 | 10.2 | 10.3 | $0.128 | $0.128 |
| summarised | 0.88 | 0.85 | 0.86 | 52060 | 53275 | 52659 | 10.3 | 10.3 | $0.125 | $0.124 |
| retrieval | 0.95 | 0.95 | 0.95 | 57794 | 60561 | 59178 | 11.4 | 11.7 | $0.127 | $0.133 |
| task_state | 0.93 | 0.97 | 0.95 | 61341 | 53994 | 57571 | 12.6 | 11.8 | $0.129 | $0.120 |

## Success within a token budget (seed 0 / seed 1 / pooled)

| budget | full_history s0 / s1 / pooled | summarised s0 / s1 / pooled | retrieval s0 / s1 / pooled | task_state s0 / s1 / pooled |
|---|---|---|---|---|
| 40k | 0.00 / 0.03 / 0.01 | 0.03 / 0.05 / 0.04 | 0.30 / 0.17 / 0.24 | 0.03 / 0.15 / 0.09 |
| 45k | 0.05 / 0.07 / 0.06 | 0.42 / 0.33 / 0.38 | 0.47 / 0.30 / 0.39 | 0.20 / 0.35 / 0.28 |
| 50k | 0.12 / 0.17 / 0.15 | 0.82 / 0.78 / 0.80 | 0.68 / 0.50 / 0.59 | 0.42 / 0.65 / 0.54 |
| 55k | 0.30 / 0.33 / 0.31 | 0.88 / 0.85 / 0.86 | 0.72 / 0.62 / 0.68 | 0.57 / 0.70 / 0.64 |
| 60k | 0.53 / 0.38 / 0.45 | 0.88 / 0.85 / 0.86 | 0.80 / 0.65 / 0.72 | 0.57 / 0.75 / 0.66 |
| 65k | 0.85 / 0.82 / 0.84 | 0.88 / 0.85 / 0.86 | 0.82 / 0.70 / 0.76 | 0.70 / 0.75 / 0.72 |
| 70k | 0.97 / 0.93 / 0.95 | 0.88 / 0.85 / 0.86 | 0.85 / 0.70 / 0.78 | 0.82 / 0.82 / 0.82 |
| 80k | 1.00 / 0.95 / 0.97 | 0.88 / 0.85 / 0.86 | 0.85 / 0.78 / 0.81 | 0.85 / 0.88 / 0.86 |
| 100k | 1.00 / 0.95 / 0.97 | 0.88 / 0.85 / 0.86 | 0.88 / 0.93 / 0.90 | 0.88 / 0.97 / 0.93 |

## Reading

1. **The crossover window replicates.** On both seeds summarised leads the
   curve from about 45k tokens to about 66k and full history from there;
   retrieval leads below 45k on seed 0 and shares the lead with task state
   on seed 1. Pooled, summarised solves 0.80 of tasks at 50k tokens against
   0.15 for full history, and full history reaches 0.97 at 70k against 0.86.
   Tokens per success: summarised 52.7k, task state 57.6k, retrieval
   59.2k, full history 59.9k (12% more than summarised).
2. **Dollars stay level.** Mean cost per run is US$0.125 to 0.130 for all
   four designs pooled; task state is cheapest on seed 1 (US$0.120) and
   summarised on seed 0 (US$0.125). The dollar curve has retrieval and
   task state ahead at tight budgets, summarised at US$0.14, full history
   from US$0.16.
3. **Failures are the same kind on both seeds.** 21 pooled failures:
   summarised 11, retrieval 4, task state 4, full history 2. Eighteen are
   guard rejections of a correct value (cited a document seen only in a
   snippet or summary); three are wrong values, all retrieval, all the
   lost-latest-order mechanism described in `../pilot-long-sonnet/comparison.md`.
4. **Note-taking and re-reads are unchanged.** Seed 1: notes per run 0.7
   (full history), 0.8 (summarised), 1.9 (retrieval), 1.4 (task state);
   re-reads 0.0, 0.0, 6.7, 4.0. Task state still degenerates into a
   windowed transcript on Sonnet, but on seed 1 it is nonetheless the most
   accurate design (0.97) and cheaper than full history (54.0k against
   61.6k tokens per success), so its rank is seed-sensitive.
5. **What two seeds settle.** The window and the summarised-versus-full
   history ordering are stable; the ordering among retrieval, task state and
   full history at full budget is not (they finish 0.95 to 0.97 pooled and
   swap between seeds). The paper claims the former and not the latter.
