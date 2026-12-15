# Results

Runs: 40  Model: claude-opus-5-5

| design | runs | success | grounded/answered | mean tokens | mean prompt tokens | mean steps | mean cost | tokens per success |
|---|---|---|---|---|---|---|---|---|
| full_history | 10 | 1.00 | 1.00 | 62242 | 60597 | 10.9 | $0.2753 | 62242 |
| retrieval | 10 | 1.00 | 1.00 | 47680 | 45550 | 11.5 | $0.2248 | 47680 |
| summarised | 10 | 0.70 | 0.70 | 49360 | 44639 | 11.6 | $0.2730 | 70514 |
| task_state | 10 | 1.00 | 1.00 | 44158 | 42346 | 10.7 | $0.2056 | 44158 |

## Prompt tokens by source (estimated share)

| design | system | task | assistant | tool_output | self_note | summary | retrieval | state | stub |
|---|---|---|---|---|---|---|---|---|---|
| full_history | 0.06 | 0.05 | 0.22 | 0.67 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| retrieval | 0.08 | 0.07 | 0.44 | 0.16 | 0.00 | 0.00 | 0.14 | 0.00 | 0.12 |
| summarised | 0.09 | 0.08 | 0.12 | 0.37 | 0.00 | 0.33 | 0.00 | 0.00 | 0.00 |
| task_state | 0.08 | 0.07 | 0.36 | 0.33 | 0.00 | 0.00 | 0.00 | 0.03 | 0.12 |

## Success against token budget

![](success_vs_budget.png)

![](prompt_share_by_source.png)
