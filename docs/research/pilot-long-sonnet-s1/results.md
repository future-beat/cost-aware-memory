# Results

Runs: 160  Model: claude-sonnet-5-5

| design | runs | success | grounded/answered | mean tokens | mean prompt tokens | mean steps | mean cost | tokens per success |
|---|---|---|---|---|---|---|---|---|
| full_history | 40 | 0.95 | 0.95 | 58554 | 57132 | 10.3 | $0.1285 | 61636 |
| retrieval | 40 | 0.95 | 0.95 | 57533 | 55283 | 11.7 | $0.1331 | 60561 |
| summarised | 40 | 0.85 | 0.85 | 45284 | 41057 | 10.3 | $0.1244 | 53275 |
| task_state | 40 | 0.97 | 0.97 | 52644 | 50766 | 11.8 | $0.1203 | 53994 |

## Prompt tokens by source (estimated share)

| design | system | task | assistant | tool_output | self_note | summary | retrieval | state | stub |
|---|---|---|---|---|---|---|---|---|---|
| full_history | 0.06 | 0.05 | 0.20 | 0.69 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| retrieval | 0.06 | 0.05 | 0.46 | 0.16 | 0.00 | 0.00 | 0.13 | 0.00 | 0.13 |
| summarised | 0.09 | 0.08 | 0.09 | 0.39 | 0.00 | 0.35 | 0.00 | 0.00 | 0.00 |
| task_state | 0.07 | 0.06 | 0.39 | 0.34 | 0.00 | 0.00 | 0.00 | 0.01 | 0.13 |

## Success against token budget

![](success_vs_budget.png)

![](prompt_share_by_source.png)
