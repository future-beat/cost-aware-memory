# Results

Runs: 20  Model: claude-sonnet-5-5

| design | runs | success | grounded/answered | mean tokens | mean prompt tokens | mean steps | mean cost | tokens per success |
|---|---|---|---|---|---|---|---|---|
| full_history | 5 | 0.60 | 0.60 | 44914 | 43850 | 9.6 | $0.0983 | 74857 |
| retrieval | 5 | 0.80 | 0.80 | 37908 | 36316 | 9.8 | $0.0886 | 47385 |
| summarised | 5 | 1.00 | 1.00 | 37262 | 33773 | 9.6 | $0.1024 | 37262 |
| task_state | 5 | 1.00 | 1.00 | 44749 | 43107 | 11.0 | $0.1026 | 44749 |

## Prompt tokens by source (estimated share)

| design | system | task | assistant | tool_output | self_note | summary | retrieval | state | stub |
|---|---|---|---|---|---|---|---|---|---|
| full_history | 0.07 | 0.06 | 0.16 | 0.70 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| retrieval | 0.08 | 0.07 | 0.42 | 0.00 | 0.18 | 0.00 | 0.14 | 0.00 | 0.11 |
| summarised | 0.10 | 0.09 | 0.07 | 0.38 | 0.00 | 0.35 | 0.00 | 0.00 | 0.00 |
| task_state | 0.08 | 0.07 | 0.36 | 0.38 | 0.00 | 0.00 | 0.00 | 0.00 | 0.11 |

## Success against token budget

![](success_vs_budget.png)

![](prompt_share_by_source.png)
