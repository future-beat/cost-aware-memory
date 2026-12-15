# Results

Runs: 320  Model: claude-sonnet-5-5

| design | runs | success | grounded/answered | mean tokens | mean prompt tokens | mean steps | mean cost | tokens per success |
|---|---|---|---|---|---|---|---|---|
| full_history | 80 | 0.97 | 0.97 | 58376 | 56955 | 10.3 | $0.1281 | 59873 |
| retrieval | 80 | 0.95 | 0.95 | 56219 | 54023 | 11.6 | $0.1300 | 59178 |
| summarised | 80 | 0.86 | 0.86 | 45418 | 41165 | 10.3 | $0.1249 | 52659 |
| task_state | 80 | 0.95 | 0.95 | 54692 | 52782 | 12.2 | $0.1247 | 57571 |

## Prompt tokens by source (estimated share)

| design | system | task | assistant | tool_output | self_note | summary | retrieval | state | stub |
|---|---|---|---|---|---|---|---|---|---|
| full_history | 0.06 | 0.05 | 0.19 | 0.70 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| retrieval | 0.06 | 0.05 | 0.46 | 0.17 | 0.00 | 0.00 | 0.12 | 0.00 | 0.13 |
| summarised | 0.09 | 0.08 | 0.09 | 0.39 | 0.00 | 0.35 | 0.00 | 0.00 | 0.00 |
| task_state | 0.07 | 0.06 | 0.40 | 0.33 | 0.00 | 0.00 | 0.00 | 0.01 | 0.13 |

## Success against token budget

![](success_vs_budget.png)

![](prompt_share_by_source.png)
