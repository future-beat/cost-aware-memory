# Results

Runs: 40  Model: claude-sonnet-5-5

| design | runs | success | grounded/answered | mean tokens | mean prompt tokens | mean steps | mean cost | tokens per success |
|---|---|---|---|---|---|---|---|---|
| task_state_forced | 40 | 1.00 | 1.00 | 76314 | 73991 | 16.8 | $0.1712 | 76314 |

## Prompt tokens by source (estimated share)

| design | system | task | assistant | tool_output | self_note | summary | retrieval | state | stub | rule |
|---|---|---|---|---|---|---|---|---|---|---|
| task_state_forced | 0.08 | 0.07 | 0.31 | 0.25 | 0.00 | 0.00 | 0.00 | 0.08 | 0.19 | 0.01 |

## Success against token budget

![](success_vs_budget.png)

![](prompt_share_by_source.png)
