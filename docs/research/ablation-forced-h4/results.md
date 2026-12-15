# Results

Runs: 40  Model: claude-sonnet-5-5

| design | runs | success | grounded/answered | mean tokens | mean prompt tokens | mean steps | mean cost | tokens per success |
|---|---|---|---|---|---|---|---|---|
| task_state_forced | 40 | 1.00 | 1.00 | 29420 | 28165 | 9.8 | $0.0689 | 29420 |

## Prompt tokens by source (estimated share)

| design | system | task | assistant | tool_output | self_note | summary | retrieval | state | stub | rule |
|---|---|---|---|---|---|---|---|---|---|---|
| task_state_forced | 0.14 | 0.07 | 0.25 | 0.33 | 0.00 | 0.00 | 0.00 | 0.07 | 0.12 | 0.02 |

## Success against token budget

![](success_vs_budget.png)

![](prompt_share_by_source.png)
