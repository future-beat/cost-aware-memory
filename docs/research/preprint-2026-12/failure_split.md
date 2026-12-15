# Failure split

Every unsuccessful run, classified by `scripts/failure_split.py`.

| grid | runs | design | source never opened | source opened, extra unread citation | source not cited | wrong value | no answer |
|---|---|---|---|---|---|---|---|
| Sonnet, 4-hop workload | 160 | summarised | 0 | 2 | 0 | 0 | 0 |
| Sonnet, 4-hop workload | 160 | retrieval | 1 | 0 | 0 | 0 | 0 |
| Sonnet, 4-hop workload | 160 | full history | 0 | 2 | 0 | 0 | 0 |
| Sonnet, 4-hop workload | 160 | task state | 0 | 1 | 0 | 0 | 1 |
| Sonnet, 6-hop workload (2 seeds) | 320 | summarised | 0 | 11 | 0 | 0 | 0 |
| Sonnet, 6-hop workload (2 seeds) | 320 | task state | 1 | 3 | 0 | 0 | 0 |
| Sonnet, 6-hop workload (2 seeds) | 320 | retrieval | 1 | 0 | 0 | 3 | 0 |
| Sonnet, 6-hop workload (2 seeds) | 320 | full history | 0 | 2 | 0 | 0 | 0 |
| Opus, 4-hop workload | 40 | retrieval | 0 | 1 | 0 | 0 | 0 |
| Opus, 6-hop workload | 40 | summarised | 0 | 3 | 0 | 0 | 0 |
| Sonnet, same-turn rule (3 grids) | 120 | forced, same turn | 1 | 3 | 0 | 0 | 0 |
| Sonnet, separate-turn rule (2 grids) | 80 | (no failures) | 0 | 0 | 0 | 0 | 0 |
| all | | | 4 | 28 | 0 | 3 | 1 |

## Guard rejections, one line each

| grid | task | design | class | source | unread citations |
|---|---|---|---|---|---|
| Sonnet, 4-hop workload | records-h4-s0-010 | summarised | source opened, extra unread citation | POL-1010 | PRD-2019 |
| Sonnet, 4-hop workload | records-h4-s0-018 | retrieval | source never opened | POL-1005 | POL-1005 |
| Sonnet, 4-hop workload | records-h4-s0-022 | full history | source opened, extra unread citation | POL-1008 | PRD-2026 |
| Sonnet, 4-hop workload | records-h4-s0-022 | task state | source opened, extra unread citation | POL-1008 | PRD-2026 |
| Sonnet, 4-hop workload | records-h4-s0-031 | full history | source opened, extra unread citation | POL-1016 | PRD-2045 |
| Sonnet, 4-hop workload | records-h4-s0-031 | summarised | source opened, extra unread citation | POL-1016 | PRD-2045 |
| Sonnet, 6-hop workload (2 seeds) | records-h6-s0-001 | summarised | source opened, extra unread citation | SVC-7032 | ADD-4032 |
| Sonnet, 6-hop workload (2 seeds) | records-h6-s0-001 | task state | source opened, extra unread citation | SVC-7032 | ADD-4032 |
| Sonnet, 6-hop workload (2 seeds) | records-h6-s0-009 | summarised | source opened, extra unread citation | SVC-7062 | POL-1012, PRD-2018 |
| Sonnet, 6-hop workload (2 seeds) | records-h6-s0-017 | summarised | source opened, extra unread citation | SVC-7062 | ADD-4062 |
| Sonnet, 6-hop workload (2 seeds) | records-h6-s0-017 | task state | source never opened | SVC-7062 | SVC-7062, ADD-4062 |
| Sonnet, 6-hop workload (2 seeds) | records-h6-s0-025 | summarised | source opened, extra unread citation | SVC-7098 | POL-1019 |
| Sonnet, 6-hop workload (2 seeds) | records-h6-s0-032 | summarised | source opened, extra unread citation | SVC-7015 | POL-1003, PRD-2005 |
| Sonnet, 6-hop workload (2 seeds) | records-h6-s0-039 | task state | source opened, extra unread citation | SVC-7033 | ADD-4033 |
| Sonnet, 6-hop workload (2 seeds) | records-h6-s1-000 | summarised | source opened, extra unread citation | SVC-7095 | PRD-2034 |
| Sonnet, 6-hop workload (2 seeds) | records-h6-s1-001 | summarised | source opened, extra unread citation | SVC-7051 | POL-1010 |
| Sonnet, 6-hop workload (2 seeds) | records-h6-s1-005 | retrieval | source never opened | SVC-7052 | SVC-7052 |
| Sonnet, 6-hop workload (2 seeds) | records-h6-s1-009 | full history | source opened, extra unread citation | SVC-7052 | PRD-2044 |
| Sonnet, 6-hop workload (2 seeds) | records-h6-s1-018 | summarised | source opened, extra unread citation | SVC-7037 | ADD-4037 |
| Sonnet, 6-hop workload (2 seeds) | records-h6-s1-030 | summarised | source opened, extra unread citation | SVC-7027 | POL-1005 |
| Sonnet, 6-hop workload (2 seeds) | records-h6-s1-036 | full history | source opened, extra unread citation | SVC-7096 | ADD-4096 |
| Sonnet, 6-hop workload (2 seeds) | records-h6-s1-036 | summarised | source opened, extra unread citation | SVC-7096 | ADD-4096, POL-1019 |
| Sonnet, 6-hop workload (2 seeds) | records-h6-s1-036 | task state | source opened, extra unread citation | SVC-7096 | ADD-4096 |
| Sonnet, 6-hop workload (2 seeds) | records-h6-s1-037 | summarised | source opened, extra unread citation | SVC-7031 | PRD-2010 |
| Opus, 4-hop workload | records-h4-s0-002 | retrieval | source opened, extra unread citation | POL-1018 | CUS-3017 |
| Opus, 6-hop workload | records-h6-s0-002 | summarised | source opened, extra unread citation | SVC-7067 | POL-1013 |
| Opus, 6-hop workload | records-h6-s0-005 | summarised | source opened, extra unread citation | SVC-7002 | ORD-5008 |
| Opus, 6-hop workload | records-h6-s0-007 | summarised | source opened, extra unread citation | SVC-7078 | POL-1015 |
| Sonnet, same-turn rule (3 grids) | records-h4-s0-010 | forced, same turn | source opened, extra unread citation | POL-1010 | PRD-2019 |
| Sonnet, same-turn rule (3 grids) | records-h6-s0-002 | forced, same turn | source never opened | SVC-7067 | none |
| Sonnet, same-turn rule (3 grids) | records-h6-s1-018 | forced, same turn | source opened, extra unread citation | SVC-7037 | ADD-4037, PRD-2031 |
| Sonnet, same-turn rule (3 grids) | records-h6-s1-036 | forced, same turn | source opened, extra unread citation | SVC-7096 | ADD-4096 |
