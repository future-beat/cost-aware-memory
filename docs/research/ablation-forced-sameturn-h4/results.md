# Results

Runs: 40  Model: claude-sonnet-5-5

| design | runs | success | grounded/answered | mean tokens | mean prompt tokens | mean steps | mean cost | tokens per success |
|---|---|---|---|---|---|---|---|---|
| task_state_forced_sameturn | 40 | 0.97 | 0.97 | 22297 | 21077 | 7.5 | $0.0544 | 22869 |

## Prompt tokens by source (estimated share)

| design | system | task | assistant | tool_output | self_note | summary | retrieval | state | stub | rule |
|---|---|---|---|---|---|---|---|---|---|---|
| task_state_forced_sameturn | 0.14 | 0.07 | 0.23 | 0.42 | 0.00 | 0.00 | 0.00 | 0.04 | 0.07 | 0.03 |

## Success against token budget

![](success_vs_budget.png)

![](prompt_share_by_source.png)
