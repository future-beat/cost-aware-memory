# Results

Runs: 20  Model: claude-opus-5-5

| design | runs | success | grounded/answered | mean tokens | mean prompt tokens | mean steps | mean cost | tokens per success |
|---|---|---|---|---|---|---|---|---|
| full_history | 5 | 1.00 | 1.00 | 32003 | 30962 | 9.0 | $0.1447 | 32003 |
| retrieval | 5 | 1.00 | 1.00 | 27728 | 26362 | 8.8 | $0.1328 | 27728 |
| summarised | 5 | 1.00 | 1.00 | 28611 | 25909 | 8.6 | $0.1577 | 28611 |
| task_state | 5 | 0.80 | 0.80 | 23624 | 22534 | 8.2 | $0.1119 | 29530 |

## Prompt tokens by source (estimated share)

| design | system | task | assistant | tool_output | self_note | summary | retrieval | state | stub |
|---|---|---|---|---|---|---|---|---|---|
| full_history | 0.10 | 0.05 | 0.17 | 0.67 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| retrieval | 0.11 | 0.06 | 0.41 | 0.00 | 0.17 | 0.00 | 0.17 | 0.00 | 0.08 |
| summarised | 0.13 | 0.07 | 0.12 | 0.39 | 0.00 | 0.30 | 0.00 | 0.00 | 0.00 |
| task_state | 0.15 | 0.07 | 0.24 | 0.42 | 0.00 | 0.00 | 0.00 | 0.02 | 0.09 |

## Success against token budget

![](success_vs_budget.png)

![](prompt_share_by_source.png)
