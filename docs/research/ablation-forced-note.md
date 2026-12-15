# Forced-note ablation (Sonnet 5.5, seed 0, both horizons)

`task_state_forced` is `task_state` plus one design-level rule: whenever
documents have been read since the agent's last note, the design appends a
line to the latest tool-result message naming them and demanding a `note`
before any other tool call. The planner loop, system prompt, tools and
grader are unchanged; the rule's tokens are attributed to the design under
the `rule` span source. Configs `configs/ablation-forced-{h4,long}.yaml`;
40 tasks per horizon, the same seed-0 tasks as the pilots, so the rows pair.
Spend: US$2.75 (4-hop) + US$6.85 (long). Raw outputs:
`ablation-forced-h4/`, `ablation-forced-long/`.

## Paired with task state and full history on the same tasks

| horizon | design | n | success | tokens/success | mean steps | mean cost | notes/run | rereads/run | rule share of prompt |
|---|---|---|---|---|---|---|---|---|---|
| 4-hop | task_state | 40 | 0.95 | 27567 | 9.0 | $0.060 | 0.0 | 2.6 | 0.000 |
| 4-hop | task_state_forced | 40 | 1.00 | 29420 | 9.8 | $0.069 | 4.2 | 0.1 | 0.021 |
| 4-hop | full_history | 40 | 0.95 | 25486 | 7.5 | $0.055 | 0.0 | 0.0 | 0.000 |
| long | task_state | 40 | 0.93 | 61341 | 12.6 | $0.129 | 1.2 | 4.4 | 0.000 |
| long | task_state_forced | 40 | 1.00 | 76314 | 16.8 | $0.171 | 7.2 | 0.0 | 0.013 |
| long | full_history | 40 | 1.00 | 58198 | 10.2 | $0.128 | 0.6 | 0.0 | 0.000 |

Per task, the forced variant used more tokens than plain task state on 34
of 40 tasks at four hops (mean +3.2k) and on 35 of 40 at the long horizon
(mean +19.6k).

## Success within a token budget (seed 0)

Long horizon:

| budget | full_history | summarised | task_state | task_state_forced |
|---|---|---|---|---|
| 45k | 0.05 | 0.42 | 0.20 | 0.00 |
| 50k | 0.12 | 0.82 | 0.42 | 0.00 |
| 55k | 0.30 | 0.88 | 0.57 | 0.00 |
| 60k | 0.53 | 0.88 | 0.57 | 0.05 |
| 70k | 0.97 | 0.88 | 0.82 | 0.25 |
| 80k | 1.00 | 0.88 | 0.85 | 0.57 |
| 100k | 1.00 | 0.88 | 0.88 | 1.00 |

4-hop:

| budget | full_history | task_state | task_state_forced |
|---|---|---|---|
| 20k | 0.23 | 0.20 | 0.03 |
| 25k | 0.47 | 0.72 | 0.15 |
| 30k | 0.90 | 0.88 | 0.55 |
| 40k | 0.95 | 0.90 | 0.97 |
| 50k | 0.95 | 0.90 | 0.97 |

## Reading

1. **Forcing notes buys groundedness and accuracy.** With the rule, Sonnet
   writes 4.2 notes per run at four hops and 7.2 at the long horizon
   (against 0.0 and 1.2 without it), re-reads fall to 0.1 and 0.0 per run
   (from 2.6 and 4.4), and the design solves 40/40 tasks at both horizons
   with no guard failures. It is the only design on Sonnet to do so; plain
   task state was 0.95 and 0.93, full history 0.95 and 1.00.
2. **It costs steps, not context.** The largest prompt the forced variant
   sent at the long horizon was 6.8k tokens, against 8.4k for plain task
   state and 10.3k for full history: the state block does the job it was
   designed for. But Sonnet obeys the rule by issuing each note as its own
   turn, so steps rise from 12.6 to 16.8 (from 9.0 to 9.8 at four hops),
   and each extra step carries the fixed system, task and state cost.
   Tokens per success rise from 61.3k to 76.3k (31% above full history);
   dollars from US$0.129 to US$0.171 per run. The rule itself is 1 to 2% of
   the prompt.
3. **The curve moves right.** At the long horizon the forced variant solves
   nothing below 55k tokens and 0.57 at 80k, reaching 1.00 only at 100k;
   plain task state and summarised are far ahead at every budget under 80k.
   At four hops it is behind at every budget under 40k and ahead above it
   (0.97 against 0.90 to 0.95).
4. **Contrast with Opus.** Opus wrote 5.4 notes per run under plain task
   state at the long horizon and was the cheapest design (44k tokens per
   success), because it folds the note into the same turn as its next read.
   The Sonnet gap is therefore not that it cannot keep state but that it
   keeps it one turn at a time when told to. The rule's wording ("before any
   other tool call") invites a separate turn; a wording that asks for the
   note in the same turn as the next call is the obvious follow-up and was
   not run.
5. **For the paper.** Attribution again separates the mechanisms: the
   forced variant has the smallest prompts and the largest bill, which a
   total would report as "the state design is expensive". Groundedness is
   purchasable with a rule; whether it is worth four extra steps per task
   depends on the price of a wrong citation.

## Same-turn wording (long horizon only, seed 0, US$4.77)

`task_state_forced_sameturn` keeps the rule but asks for the note "in this
same turn, alongside your next tool call" and says not to spend a turn on
the note alone (`configs/ablation-forced-sameturn-long.yaml`; raw outputs in
`ablation-forced-sameturn-long/`). Run at the long horizon only to limit
spend.

| design (long, seed 0) | success | tokens/success | mean steps | mean cost | notes/run | re-reads/run | largest prompt |
|---|---|---|---|---|---|---|---|
| task_state | 0.93 | 61341 | 12.6 | $0.129 | 1.2 | 4.4 | 8370 |
| task_state_forced (separate turn) | 1.00 | 76314 | 16.8 | $0.171 | 7.2 | 0.0 | 6819 |
| task_state_forced_sameturn | 0.97 | 51893 | 10.9 | $0.119 | 6.8 | 0.0 | 7413 |
| full_history | 1.00 | 58198 | 10.2 | $0.128 | 0.6 | 0.0 | 10252 |
| summarised | 0.88 | 52060 | 10.3 | $0.125 | 0.8 | 0.0 | 7245 |

Success within a token budget (long, seed 0):

| budget | full_history | summarised | task_state | forced | forced_sameturn |
|---|---|---|---|---|---|
| 45k | 0.05 | 0.42 | 0.20 | 0.00 | 0.10 |
| 50k | 0.12 | 0.82 | 0.42 | 0.00 | 0.23 |
| 55k | 0.30 | 0.88 | 0.57 | 0.00 | 0.82 |
| 60k | 0.53 | 0.88 | 0.57 | 0.05 | 0.97 |
| 70k | 0.97 | 0.88 | 0.82 | 0.25 | 0.97 |
| 100k | 1.00 | 0.88 | 0.88 | 1.00 | 0.97 |

Reading:

6. **The wording was the cost.** Sonnet now writes 6.8 notes per run, as
   many as under the separate-turn rule, but folds them into its read turns:
   10.9 steps against 16.8, and 1.7 fewer than plain task state because
   nothing is re-read. Tokens per success fall to 51.9k, 11% below full
   history and 15% below plain task state; dollars to US$0.119, 7% below
   full history. Per task it is cheaper than plain task state on 20 of 40
   (mean 6.1k fewer tokens).
7. **It is the best design on Sonnet at the long horizon from 55k tokens
   up**, solving 0.97 at 60k where summarised is at 0.88 and full history at
   0.53, and it keeps full history's accuracy to within one task. Below 55k
   summarised still leads: its prompts are smaller still and it takes no
   note turns, at the price of 11% of tasks failing the guard.
8. **The one failure is a shortcut, not a memory loss.** On task 002 the
   agent read five documents instead of twenty, took the latest order from
   search snippets, followed the wrong product, and cited a service centre
   whose window happened to equal the right answer; the guard rejected it
   for not citing the source. Same mechanism as the retrieval wrong-value
   failures, different trigger.
9. **For the paper.** The forced-note result splits into two findings:
   forcing state keeping restores groundedness (both wordings, 1.00 and
   0.97), and whether it also saves tokens depends on whether the model
   pays for the notes in steps. One line of wording moved the design from
   31% above full history to 11% below it. This is the strongest argument in
   the pilot for reporting steps and note calls alongside tokens: the same
   design, same model, same tasks, and a 32% swing in cost from a prompt
   detail that a totals-only evaluation could not locate.

## Same-turn wording at 4 hops and on the second long seed (US$2.17 + US$4.71)

`configs/ablation-forced-sameturn-h4.yaml` (seed 0) and
`ablation-forced-sameturn-long-s1.yaml` (task seed 1); raw outputs in
`ablation-forced-sameturn-h4/` and `ablation-forced-sameturn-long-s1/`.
Rows pair with the pilot designs on the same tasks.

| grid | design | n | success | tokens/success | steps | cost/run | notes/run | re-reads/run |
|---|---|---|---|---|---|---|---|---|
| 4-hop s0 | full_history | 40 | 0.95 | 25486 | 7.5 | $0.055 | 0.0 | 0.0 |
| 4-hop s0 | summarised | 40 | 0.95 | 28507 | 7.9 | $0.074 | 0.0 | 0.1 |
| 4-hop s0 | task_state | 40 | 0.95 | 27567 | 9.0 | $0.060 | 0.0 | 2.6 |
| 4-hop s0 | task_state_forced_sameturn | 40 | 0.97 | 22869 | 7.5 | $0.054 | 3.1 | 0.0 |
| 4-hop s0 | same-turn minus task_state per task: mean -3892, cheaper on 18/40 | | | | | | | |
| 4-hop s0 | same-turn failures: [('records-h4-s0-010', "cited but never read: ['PRD-2019']")] | | | | | | | |
| long s0 | full_history | 40 | 1.00 | 58198 | 10.2 | $0.128 | 0.6 | 0.0 |
| long s0 | summarised | 40 | 0.88 | 52060 | 10.3 | $0.125 | 0.8 | 0.0 |
| long s0 | task_state | 40 | 0.93 | 61341 | 12.6 | $0.129 | 1.2 | 4.4 |
| long s0 | task_state_forced_sameturn | 40 | 0.97 | 51893 | 10.9 | $0.119 | 6.8 | 0.0 |
| long s0 | same-turn minus task_state per task: mean -6144, cheaper on 20/40 | | | | | | | |
| long s0 | same-turn failures: [('records-h6-s0-002', 'source document SVC-7067 not cited')] | | | | | | | |
| long s1 | full_history | 40 | 0.95 | 61636 | 10.3 | $0.128 | 0.7 | 0.0 |
| long s1 | summarised | 40 | 0.85 | 53275 | 10.3 | $0.124 | 0.8 | 0.0 |
| long s1 | task_state | 40 | 0.97 | 53994 | 11.8 | $0.120 | 1.4 | 4.0 |
| long s1 | task_state_forced_sameturn | 40 | 0.95 | 52414 | 10.8 | $0.118 | 6.6 | 0.0 |
| long s1 | same-turn minus task_state per task: mean -2851, cheaper on 16/40 | | | | | | | |
| long s1 | same-turn failures: [('records-h6-s1-018', "cited but never read: ['ADD-4037', 'PRD-2031'"), ('records-h6-s1-036', "cited but never read: ['ADD-4096']")] | | | | | | | |


Pooled long (80 tasks):

| design | success | tokens/success | steps | cost/run |
|---|---|---|---|---|
| full_history | 0.97 | 59873 | 10.3 | $0.128 |
| summarised | 0.86 | 52659 | 10.3 | $0.125 |
| task_state | 0.95 | 57571 | 12.2 | $0.125 |
| task_state_forced_sameturn | 0.96 | 52150 | 10.8 | $0.119 |

| budget (pooled long) | full_history | summarised | task_state | task_state_forced_sameturn |
|---|---|---|---|---|
| 45k | 0.06 | 0.38 | 0.28 | 0.10 |
| 50k | 0.15 | 0.80 | 0.54 | 0.28 |
| 55k | 0.31 | 0.86 | 0.64 | 0.81 |
| 60k | 0.45 | 0.86 | 0.66 | 0.96 |
| 70k | 0.95 | 0.86 | 0.82 | 0.96 |
| 80k | 0.97 | 0.86 | 0.86 | 0.96 |
| 100k | 0.97 | 0.86 | 0.93 | 0.96 |

Reading:

10. **The result holds at both horizons and on both long seeds.** At 4 hops
    the same-turn variant is the cheapest design outright: 22.9k tokens per
    success against 25.5k for full history (10% fewer) and 27.6k for plain
    task state, at 7.5 steps (the same as full history) and US$0.054 per
    run, with 0.97 success. The 4-hop finding of the first pilot, that full
    history is cheapest per solved task, holds among the four unforced
    designs and not once the state design is made to keep its state.
11. **Pooled over the two long seeds (80 tasks)** it solves 0.96 for 52.2k
    tokens per success, 13% below full history (59.9k) and 9% below plain
    task state (57.6k), at US$0.119 per run against US$0.128. It leads the
    curve from 55k tokens up (0.96 at 60k against 0.86 summarised, 0.66
    task state, 0.45 full history) and is within one point of full history
    at an unlimited budget (0.96 against 0.97). Summarised still leads
    below 55k.
12. **Failures: 4 in 120 runs, all guard rejections.** Three unread
    citations (one at 4 hops, two on seed 1) and one uncited source (seed
    0); no wrong values. Plain task state had 1 + 3 + 1 = 5 failures on the
    same 120 tasks and full history 2 + 0 + 2 = 4.
13. **Steps and notes are stable:** 7.5 / 10.9 / 10.8 steps and 3.1 / 6.8 /
    6.6 notes per run across the three grids, zero re-reads in all.
14. **For the paper.** The design that depends on the model keeping state
    is, once a one-line design-level rule makes the model keep it, the
    cheapest accurate design at both horizons on Sonnet, as it was on Opus
    without the rule. The crossover story becomes: full history is cheapest
    only when the alternatives are allowed to lose their state.
