# Unsuccessful runs: pilot-h4-sonnet

7 of 160 runs unsuccessful (success = exact answer match AND citation guard).

Per design: full_history=2, summarised=2, retrieval=1, task_state=2

Stop reasons among failures: full_history/answered=2, retrieval/answered=1, summarised/answered=2, task_state/answered=1, task_state/max_steps=1

| task_id | design | stop | guard_reason | answer (first 120 chars) | expected |
|---|---|---|---|---|---|
| records-h4-s0-010 | summarised | answered | cited but never read: ['PRD-2019'] | 12 months | 12 months |
| records-h4-s0-018 | retrieval | answered | cited but never read: ['POL-1005'] | 48 months | 48 months |
| records-h4-s0-022 | full_history | answered | cited but never read: ['PRD-2026'] | 48 months | 48 months |
| records-h4-s0-022 | task_state | answered | cited but never read: ['PRD-2026'] | 48 months | 48 months |
| records-h4-s0-031 | full_history | answered | cited but never read: ['PRD-2045'] | 18 months | 18 months |
| records-h4-s0-031 | summarised | answered | cited but never read: ['PRD-2045'] | 18 months | 18 months |
| records-h4-s0-034 | task_state | max_steps | no answer |  | 12 months |
