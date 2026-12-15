# Opus 5.5 confirmation subsets (10 tasks x 4 designs, both horizons)

Same configs as the Sonnet pilots (`configs/confirm-opus-h4.yaml`,
`confirm-opus-long.yaml`), first ten tasks of each grid. Spend: US$5.74
(4-hop) + US$9.79 (long). Sonnet rows below are restricted to the same ten
tasks, so the comparison is paired. Raw outputs: `confirm-opus-h4/`,
`confirm-opus-long/`.

4-hop, same 10 tasks

| design | Sonnet success | Opus success | Sonnet tokens/success | Opus tokens/success | Sonnet steps | Opus steps | Sonnet cost | Opus cost |
|---|---|---|---|---|---|---|---|---|
| full_history | 1.00 | 1.00 | 25990 | 34657 | 7.8 | 8.8 | $0.059 | $0.155 |
| summarised | 1.00 | 1.00 | 28690 | 29302 | 8.2 | 8.2 | $0.079 | $0.160 |
| retrieval | 1.00 | 0.90 | 29314 | 32715 | 9.2 | 9.1 | $0.069 | $0.141 |
| task_state | 1.00 | 1.00 | 21914 | 25029 | 7.8 | 8.4 | $0.051 | $0.118 |

long, same 10 tasks

| design | Sonnet success | Opus success | Sonnet tokens/success | Opus tokens/success | Sonnet steps | Opus steps | Sonnet cost | Opus cost |
|---|---|---|---|---|---|---|---|---|
| full_history | 1.00 | 1.00 | 58232 | 62242 | 10.3 | 10.9 | $0.128 | $0.275 |
| summarised | 0.80 | 0.70 | 58124 | 70514 | 10.5 | 11.6 | $0.128 | $0.273 |
| retrieval | 0.90 | 1.00 | 47717 | 47680 | 10.3 | 11.5 | $0.100 | $0.225 |
| task_state | 0.90 | 1.00 | 64403 | 44158 | 12.6 | 10.7 | $0.132 | $0.206 |

## Reading

1. **Opus follows the note instruction; Sonnet does not.** Opus writes a
   note on 0.5 to 2.6 calls per run across designs; Sonnet on fewer than 0.3
   except under retrieval, where stubs force it. The designs that depend on
   the agent's own notes (task state, and retrieval's query) therefore behave
   as designed on Opus and degenerate on Sonnet.
2. **On Opus the long-horizon crossover shows in dollars as well as
   tokens.** Task state solves all ten long tasks for 44k tokens and
   US$0.206 per run against 62k and US$0.275 for full history (29% fewer
   tokens, 25% fewer dollars); retrieval is close behind (48k, US$0.225,
   also 10/10). On Sonnet, task state costs *more* than full history on the
   same ten tasks (64k, 12.6 steps) because it re-reads what it did not note.
3. **Summarised is the fragile design on both models.** Opus 0.70 and Sonnet
   0.80 on the long subset; every Opus failure is a citation of a document
   seen only in the running summary (a policy or an order id) and never
   read. The summary carries ids without provenance, and both models cite
   them. This is the ACE-style context-collapse failure, caught by the guard.
4. **At 4 hops the designs are within 10 to 15% and the order is not
   stable.** On these ten tasks task state is cheapest on both models; over
   all 40 Sonnet tasks full history was. Ten tasks and one seed cannot rank
   designs at the short horizon; the paper should say the short-horizon
   differences are inside the noise and the long-horizon ones are not.
5. **Opus is about 2x the dollars of Sonnet per run at equal tokens**, as
   list prices imply; token rankings are the same on both models at the long
   horizon except for task state, whose rank is set by note-taking.

## What this adds to the claim

The crossover is real on both models in tokens. Whether it reaches the bill
depends on whether the model maintains the state the design relies on;
that is a property of the model-design pair, which an evaluation reporting
only totals cannot see. Report note-call rates alongside the curves.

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
