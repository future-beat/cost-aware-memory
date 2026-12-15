# Results

Runs: 40  Model: claude-sonnet-5-5

| design | runs | success | grounded/answered | mean tokens | mean prompt tokens | mean steps | mean cost | tokens per success |
|---|---|---|---|---|---|---|---|---|
| task_state_forced_sameturn | 40 | 0.95 | 0.95 | 49793 | 47532 | 10.8 | $0.1177 | 52414 |

## Prompt tokens by source (estimated share)

| design | system | task | assistant | tool_output | self_note | summary | retrieval | state | stub | rule |
|---|---|---|---|---|---|---|---|---|---|---|
| task_state_forced_sameturn | 0.08 | 0.07 | 0.34 | 0.31 | 0.00 | 0.00 | 0.00 | 0.06 | 0.13 | 0.02 |

## Success against token budget

![](success_vs_budget.png)

![](prompt_share_by_source.png)
