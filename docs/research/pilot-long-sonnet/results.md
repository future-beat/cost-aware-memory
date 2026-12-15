# Results

Runs: 160  Model: claude-sonnet-5-5

| design | runs | success | grounded/answered | mean tokens | mean prompt tokens | mean steps | mean cost | tokens per success |
|---|---|---|---|---|---|---|---|---|
| full_history | 40 | 1.00 | 1.00 | 58198 | 56777 | 10.2 | $0.1278 | 58198 |
| retrieval | 40 | 0.95 | 0.95 | 54905 | 52764 | 11.4 | $0.1269 | 57794 |
| summarised | 40 | 0.88 | 0.88 | 45552 | 41274 | 10.3 | $0.1253 | 52060 |
| task_state | 40 | 0.93 | 0.93 | 56740 | 54797 | 12.6 | $0.1290 | 61341 |

## Prompt tokens by source (estimated share)

| design | system | task | assistant | tool_output | self_note | summary | retrieval | state | stub |
|---|---|---|---|---|---|---|---|---|---|
| full_history | 0.06 | 0.05 | 0.19 | 0.70 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| retrieval | 0.06 | 0.06 | 0.45 | 0.17 | 0.00 | 0.00 | 0.12 | 0.00 | 0.14 |
| summarised | 0.09 | 0.08 | 0.09 | 0.39 | 0.00 | 0.35 | 0.00 | 0.00 | 0.00 |
| task_state | 0.07 | 0.06 | 0.41 | 0.32 | 0.00 | 0.00 | 0.00 | 0.01 | 0.13 |

## Success against token budget

![](success_vs_budget.png)

![](prompt_share_by_source.png)
