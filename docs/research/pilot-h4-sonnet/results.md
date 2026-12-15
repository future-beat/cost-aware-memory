# Results

Runs: 160  Model: claude-sonnet-5-5

| design | runs | success | grounded/answered | mean tokens | mean prompt tokens | mean steps | mean cost | tokens per success |
|---|---|---|---|---|---|---|---|---|
| full_history | 40 | 0.95 | 0.95 | 24211 | 23436 | 7.5 | $0.0546 | 25486 |
| retrieval | 40 | 0.97 | 0.97 | 26920 | 25779 | 9.2 | $0.0630 | 27610 |
| summarised | 40 | 0.95 | 0.95 | 27082 | 24597 | 7.9 | $0.0740 | 28507 |
| task_state | 40 | 0.95 | 0.97 | 26189 | 25211 | 9.0 | $0.0602 | 27567 |

## Prompt tokens by source (estimated share)

| design | system | task | assistant | tool_output | self_note | summary | retrieval | state | stub | rule |
|---|---|---|---|---|---|---|---|---|---|---|
| full_history | 0.13 | 0.06 | 0.17 | 0.65 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| retrieval | 0.12 | 0.06 | 0.38 | 0.18 | 0.00 | 0.00 | 0.16 | 0.00 | 0.09 | 0.00 |
| summarised | 0.13 | 0.06 | 0.10 | 0.39 | 0.00 | 0.32 | 0.00 | 0.00 | 0.00 | 0.00 |
| task_state | 0.13 | 0.06 | 0.31 | 0.40 | 0.00 | 0.00 | 0.00 | 0.00 | 0.09 | 0.00 |

## Success against token budget

![](success_vs_budget.png)

![](prompt_share_by_source.png)
