# Results

Runs: 40  Model: claude-opus-5-5

| design | runs | success | grounded/answered | mean tokens | mean prompt tokens | mean steps | mean cost | tokens per success |
|---|---|---|---|---|---|---|---|---|
| full_history | 10 | 1.00 | 1.00 | 34657 | 33636 | 8.8 | $0.1550 | 34657 |
| retrieval | 10 | 0.90 | 0.90 | 29444 | 28005 | 9.1 | $0.1408 | 32715 |
| summarised | 10 | 1.00 | 1.00 | 29302 | 26653 | 8.2 | $0.1596 | 29302 |
| task_state | 10 | 1.00 | 1.00 | 25029 | 23902 | 8.4 | $0.1181 | 25029 |

## Prompt tokens by source (estimated share)

| design | system | task | assistant | tool_output | self_note | summary | retrieval | state | stub |
|---|---|---|---|---|---|---|---|---|---|
| full_history | 0.10 | 0.05 | 0.19 | 0.66 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| retrieval | 0.11 | 0.05 | 0.43 | 0.16 | 0.00 | 0.00 | 0.17 | 0.00 | 0.08 |
| summarised | 0.12 | 0.06 | 0.12 | 0.40 | 0.00 | 0.30 | 0.00 | 0.00 | 0.00 |
| task_state | 0.14 | 0.07 | 0.27 | 0.41 | 0.00 | 0.00 | 0.00 | 0.02 | 0.09 |

## Success against token budget

![](success_vs_budget.png)

![](prompt_share_by_source.png)
