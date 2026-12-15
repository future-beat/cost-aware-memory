# Bootstrap confidence intervals

95% percentile intervals, 10,000 resamples of tasks with replacement, seed 20261215. Computed by `scripts/bootstrap_ci.py`.

## Sonnet 5.5, 4-hop workload (`sonnet-4hop`)

| design | tasks | success | tokens per solved | list $ per solved | cache $ per solved | list $ per run | cache $ per run |
|---|---|---|---|---|---|---|---|
| full history | 40 | 0.95 [0.88, 1.00] | 25.5 [23.5, 27.9]k | 0.057 [0.053, 0.063] | 0.025 [0.023, 0.027] | 0.055 [0.051, 0.058] | 0.024 [0.023, 0.025] |
| summarised | 40 | 0.95 [0.88, 1.00] | 28.5 [26.6, 30.9]k | 0.078 [0.073, 0.084] | 0.065 [0.061, 0.071] | 0.074 [0.070, 0.078] | 0.062 [0.059, 0.065] |
| retrieval | 40 | 0.97 [0.93, 1.00] | 27.6 [23.7, 32.3]k | 0.065 [0.056, 0.075] | 0.036 [0.032, 0.041] | 0.063 [0.055, 0.072] | 0.035 [0.032, 0.039] |
| task state | 40 | 0.95 [0.88, 1.00] | 27.6 [22.4, 35.1]k | 0.063 [0.052, 0.080] | 0.038 [0.034, 0.045] | 0.060 [0.051, 0.072] | 0.036 [0.033, 0.040] |

## Sonnet 5.5, 6-hop workload (2 seeds) (`sonnet-6hop`)

| design | tasks | success | tokens per solved | list $ per solved | cache $ per solved | list $ per run | cache $ per run |
|---|---|---|---|---|---|---|---|
| full history | 80 | 0.97 [0.94, 1.00] | 59.9 [57.5, 62.7]k | 0.131 [0.126, 0.137] | 0.043 [0.042, 0.045] | 0.128 [0.124, 0.132] | 0.042 [0.041, 0.042] |
| summarised | 80 | 0.86 [0.78, 0.94] | 52.7 [48.6, 58.1]k | 0.145 [0.133, 0.160] | 0.126 [0.116, 0.139] | 0.125 [0.123, 0.127] | 0.109 [0.107, 0.110] |
| retrieval | 80 | 0.95 [0.90, 0.99] | 59.2 [52.5, 67.2]k | 0.137 [0.122, 0.155] | 0.071 [0.065, 0.078] | 0.130 [0.117, 0.145] | 0.067 [0.062, 0.073] |
| task state | 80 | 0.95 [0.90, 0.99] | 57.6 [53.3, 62.7]k | 0.131 [0.122, 0.143] | 0.077 [0.072, 0.084] | 0.125 [0.117, 0.133] | 0.074 [0.070, 0.078] |

## Sonnet 5.5, 6-hop workload, seed 0 (`sonnet-6hop-s0`)

| design | tasks | success | tokens per solved | list $ per solved | cache $ per solved | list $ per run | cache $ per run |
|---|---|---|---|---|---|---|---|
| full history | 40 | 1.00 [1.00, 1.00] | 58.2 [56.0, 60.3]k | 0.128 [0.123, 0.132] | 0.042 [0.041, 0.042] | 0.128 [0.123, 0.132] | 0.042 [0.041, 0.042] |
| summarised | 40 | 0.88 [0.78, 0.97] | 52.1 [47.1, 59.4]k | 0.143 [0.130, 0.163] | 0.125 [0.113, 0.142] | 0.125 [0.123, 0.128] | 0.109 [0.107, 0.111] |
| retrieval | 40 | 0.95 [0.88, 1.00] | 57.8 [48.3, 70.1]k | 0.134 [0.112, 0.161] | 0.069 [0.061, 0.080] | 0.127 [0.109, 0.151] | 0.066 [0.059, 0.074] |
| task state | 40 | 0.93 [0.85, 1.00] | 61.3 [54.8, 69.8]k | 0.139 [0.125, 0.158] | 0.081 [0.073, 0.092] | 0.129 [0.118, 0.142] | 0.075 [0.070, 0.081] |

## Sonnet 5.5, 4-hop workload, the 10 tasks also run on Opus (`sonnet-4hop-first10`)

| design | tasks | success | tokens per solved | list $ per solved | cache $ per solved | list $ per run | cache $ per run |
|---|---|---|---|---|---|---|---|
| full history | 10 | 1.00 [1.00, 1.00] | 26.0 [24.0, 27.8]k | 0.059 [0.054, 0.062] | 0.025 [0.023, 0.026] | 0.059 [0.054, 0.062] | 0.025 [0.023, 0.026] |
| summarised | 10 | 1.00 [1.00, 1.00] | 28.7 [26.7, 30.7]k | 0.079 [0.073, 0.085] | 0.066 [0.061, 0.071] | 0.079 [0.073, 0.085] | 0.066 [0.061, 0.071] |
| retrieval | 10 | 1.00 [1.00, 1.00] | 29.3 [22.1, 39.8]k | 0.069 [0.053, 0.093] | 0.040 [0.032, 0.050] | 0.069 [0.053, 0.093] | 0.040 [0.032, 0.050] |
| task state | 10 | 1.00 [1.00, 1.00] | 21.9 [20.9, 22.9]k | 0.051 [0.049, 0.054] | 0.035 [0.033, 0.037] | 0.051 [0.049, 0.054] | 0.035 [0.033, 0.037] |

## Sonnet 5.5, 6-hop workload, the 10 tasks also run on Opus (`sonnet-6hop-first10`)

| design | tasks | success | tokens per solved | list $ per solved | cache $ per solved | list $ per run | cache $ per run |
|---|---|---|---|---|---|---|---|
| full history | 10 | 1.00 [1.00, 1.00] | 58.2 [53.5, 62.7]k | 0.128 [0.118, 0.137] | 0.042 [0.040, 0.043] | 0.128 [0.118, 0.137] | 0.042 [0.040, 0.043] |
| summarised | 10 | 0.80 [0.50, 1.00] | 58.1 [46.6, 90.9]k | 0.160 [0.128, 0.248] | 0.139 [0.111, 0.215] | 0.128 [0.123, 0.132] | 0.111 [0.107, 0.115] |
| retrieval | 10 | 0.90 [0.70, 1.00] | 47.7 [40.9, 62.9]k | 0.111 [0.095, 0.147] | 0.062 [0.053, 0.083] | 0.100 [0.094, 0.106] | 0.056 [0.053, 0.059] |
| task state | 10 | 0.90 [0.70, 1.00] | 64.4 [54.9, 81.6]k | 0.147 [0.125, 0.186] | 0.086 [0.074, 0.110] | 0.132 [0.120, 0.144] | 0.077 [0.072, 0.083] |

## Opus 5.5, 4-hop workload, first 10 tasks (`opus-4hop`)

| design | tasks | success | tokens per solved | list $ per solved | cache $ per solved | list $ per run | cache $ per run |
|---|---|---|---|---|---|---|---|
| full history | 10 | 1.00 [1.00, 1.00] | 34.7 [31.8, 37.7]k | 0.155 [0.143, 0.168] | 0.059 [0.056, 0.062] | 0.155 [0.143, 0.168] | 0.059 [0.056, 0.062] |
| summarised | 10 | 1.00 [1.00, 1.00] | 29.3 [27.7, 31.0]k | 0.160 [0.150, 0.170] | 0.134 [0.127, 0.142] | 0.160 [0.150, 0.170] | 0.134 [0.127, 0.142] |
| retrieval | 10 | 0.90 [0.70, 1.00] | 32.7 [24.0, 46.3]k | 0.156 [0.116, 0.220] | 0.088 [0.070, 0.119] | 0.141 [0.111, 0.185] | 0.080 [0.068, 0.095] |
| task state | 10 | 1.00 [1.00, 1.00] | 25.0 [23.3, 26.7]k | 0.118 [0.111, 0.125] | 0.085 [0.081, 0.090] | 0.118 [0.111, 0.125] | 0.085 [0.081, 0.090] |

## Opus 5.5, 6-hop workload, first 10 tasks of seed 0 (`opus-6hop`)

| design | tasks | success | tokens per solved | list $ per solved | cache $ per solved | list $ per run | cache $ per run |
|---|---|---|---|---|---|---|---|
| full history | 10 | 1.00 [1.00, 1.00] | 62.2 [59.3, 65.2]k | 0.275 [0.263, 0.287] | 0.090 [0.088, 0.092] | 0.275 [0.263, 0.287] | 0.090 [0.088, 0.092] |
| summarised | 10 | 0.70 [0.40, 1.00] | 70.5 [48.7, 127.1]k | 0.390 [0.269, 0.705] | 0.337 [0.232, 0.608] | 0.273 [0.260, 0.290] | 0.236 [0.225, 0.250] |
| retrieval | 10 | 1.00 [1.00, 1.00] | 47.7 [44.6, 52.5]k | 0.225 [0.211, 0.246] | 0.118 [0.113, 0.125] | 0.225 [0.211, 0.246] | 0.118 [0.113, 0.125] |
| task state | 10 | 1.00 [1.00, 1.00] | 44.2 [42.2, 45.7]k | 0.206 [0.197, 0.213] | 0.158 [0.148, 0.166] | 0.206 [0.197, 0.213] | 0.158 [0.148, 0.166] |

## Sonnet 5.5, 4-hop, separate-turn rule (`forced-sep-4hop`)

| design | tasks | success | tokens per solved | list $ per solved | cache $ per solved | list $ per run | cache $ per run |
|---|---|---|---|---|---|---|---|
| forced, separate turn | 40 | 1.00 [1.00, 1.00] | 29.4 [27.7, 31.2]k | 0.069 [0.065, 0.073] | 0.049 [0.047, 0.052] | 0.069 [0.065, 0.073] | 0.049 [0.047, 0.052] |

## Sonnet 5.5, 6-hop seed 0, separate-turn rule (`forced-sep-6hop-s0`)

| design | tasks | success | tokens per solved | list $ per solved | cache $ per solved | list $ per run | cache $ per run |
|---|---|---|---|---|---|---|---|
| forced, separate turn | 40 | 1.00 [1.00, 1.00] | 76.3 [73.3, 79.3]k | 0.171 [0.165, 0.177] | 0.118 [0.115, 0.122] | 0.171 [0.165, 0.177] | 0.118 [0.115, 0.122] |

## Sonnet 5.5, 4-hop, same-turn rule (`forced-same-4hop`)

| design | tasks | success | tokens per solved | list $ per solved | cache $ per solved | list $ per run | cache $ per run |
|---|---|---|---|---|---|---|---|
| forced, same turn | 40 | 0.97 [0.93, 1.00] | 22.9 [21.5, 24.8]k | 0.056 [0.052, 0.060] | 0.043 [0.040, 0.046] | 0.054 [0.052, 0.056] | 0.042 [0.040, 0.044] |

## Sonnet 5.5, 6-hop (2 seeds), same-turn rule (`forced-same-6hop`)

| design | tasks | success | tokens per solved | list $ per solved | cache $ per solved | list $ per run | cache $ per run |
|---|---|---|---|---|---|---|---|
| forced, same turn | 80 | 0.96 [0.91, 1.00] | 52.2 [50.4, 54.4]k | 0.123 [0.119, 0.128] | 0.100 [0.097, 0.104] | 0.119 [0.116, 0.121] | 0.096 [0.094, 0.099] |

## Sonnet 5.5, 6-hop seed 0, same-turn rule (`forced-same-6hop-s0`)

| design | tasks | success | tokens per solved | list $ per solved | cache $ per solved | list $ per run | cache $ per run |
|---|---|---|---|---|---|---|---|
| forced, same turn | 40 | 0.97 [0.93, 1.00] | 51.9 [50.0, 54.4]k | 0.122 [0.118, 0.128] | 0.100 [0.096, 0.104] | 0.119 [0.116, 0.123] | 0.097 [0.094, 0.100] |

## Paired comparisons

Relative difference of A against B, (A - B) / B, both resampled on the same tasks. "Survives" means the 95% interval excludes zero.

| comparison | A vs B | point | 95% interval | survives |
|---|---|---|---|---|
| summarised vs full history, 6-hop, tokens per solved task (published: 12% fewer) | summarised vs full history (80 tasks) | -12.0% | [-19.3%, -2.3%] | yes |
| Opus task state vs full history, 6-hop, list dollars per solved task (published: 25% fewer) | task state vs full history (10 tasks) | -25.3% | [-28.2%, -22.5%] | yes |
| Opus task state vs full history, 6-hop, tokens per solved task (published: 29% fewer) | task state vs full history (10 tasks) | -29.1% | [-32.0%, -26.2%] | yes |
| same-turn rule vs full history, 4-hop, tokens per solved task (published: 10% below) | forced, same turn vs full history (40 tasks) | -10.3% | [-19.1%, -1.0%] | yes |
| same-turn rule vs full history, 6-hop pooled, tokens per solved task (published: 13% below) | forced, same turn vs full history (80 tasks) | -12.9% | [-16.7%, -8.7%] | yes |
| separate-turn rule vs full history, 6-hop seed 0, tokens per solved task (published: 31% above) | forced, separate turn vs full history (40 tasks) | +31.1% | [+25.2%, +37.4%] | yes |
| same-turn rule vs plain task state, 6-hop pooled, tokens per solved task (published: 9% below) | forced, same turn vs task state (80 tasks) | -9.4% | [-17.1%, -1.4%] | yes |
| summarised vs full history, sonnet-4hop, list dollars per solved task | summarised vs full history (40 tasks) | +35.6% | [+24.8%, +46.7%] | yes |
| summarised vs full history, sonnet-4hop, cache-aware dollars per solved task | summarised vs full history (40 tasks) | +161.2% | [+140.0%, +181.6%] | yes |
| summarised vs full history, sonnet-4hop, tokens per solved task | summarised vs full history (40 tasks) | +11.9% | [+3.2%, +21.0%] | yes |
| retrieval vs full history, sonnet-4hop, list dollars per solved task | retrieval vs full history (40 tasks) | +12.3% | [-4.9%, +32.6%] | no |
| retrieval vs full history, sonnet-4hop, cache-aware dollars per solved task | retrieval vs full history (40 tasks) | +46.0% | [+26.6%, +68.4%] | yes |
| retrieval vs full history, sonnet-4hop, tokens per solved task | retrieval vs full history (40 tasks) | +8.3% | [-8.5%, +28.6%] | no |
| task state vs full history, sonnet-4hop, list dollars per solved task | task state vs full history (40 tasks) | +10.2% | [-10.5%, +42.0%] | no |
| task state vs full history, sonnet-4hop, cache-aware dollars per solved task | task state vs full history (40 tasks) | +53.7% | [+34.4%, +81.3%] | yes |
| task state vs full history, sonnet-4hop, tokens per solved task | task state vs full history (40 tasks) | +8.2% | [-13.5%, +40.5%] | no |
| summarised vs full history, sonnet-6hop, list dollars per solved task | summarised vs full history (80 tasks) | +10.2% | [+0.8%, +22.1%] | yes |
| summarised vs full history, sonnet-6hop, cache-aware dollars per solved task | summarised vs full history (80 tasks) | +193.3% | [+169.6%, +223.9%] | yes |
| retrieval vs full history, sonnet-6hop, list dollars per solved task | retrieval vs full history (80 tasks) | +4.1% | [-7.5%, +18.2%] | no |
| retrieval vs full history, sonnet-6hop, cache-aware dollars per solved task | retrieval vs full history (80 tasks) | +64.8% | [+50.0%, +81.9%] | yes |
| retrieval vs full history, sonnet-6hop, tokens per solved task | retrieval vs full history (80 tasks) | -1.2% | [-12.9%, +12.9%] | no |
| task state vs full history, sonnet-6hop, list dollars per solved task | task state vs full history (80 tasks) | -0.1% | [-8.0%, +9.2%] | no |
| task state vs full history, sonnet-6hop, cache-aware dollars per solved task | task state vs full history (80 tasks) | +80.6% | [+67.9%, +95.0%] | yes |
| task state vs full history, sonnet-6hop, tokens per solved task | task state vs full history (80 tasks) | -3.8% | [-11.5%, +5.1%] | no |
| summarised vs full history, opus-6hop, list dollars per solved task | summarised vs full history (10 tasks) | +41.6% | [-2.4%, +162.2%] | no |
| summarised vs full history, opus-6hop, cache-aware dollars per solved task | summarised vs full history (10 tasks) | +275.0% | [+160.0%, +585.1%] | yes |
| summarised vs full history, opus-6hop, tokens per solved task | summarised vs full history (10 tasks) | +13.3% | [-21.5%, +107.4%] | no |
| retrieval vs full history, opus-6hop, list dollars per solved task | retrieval vs full history (10 tasks) | -18.3% | [-25.8%, -7.6%] | yes |
| retrieval vs full history, opus-6hop, cache-aware dollars per solved task | retrieval vs full history (10 tasks) | +31.4% | [+23.8%, +41.4%] | yes |
| retrieval vs full history, opus-6hop, tokens per solved task | retrieval vs full history (10 tasks) | -23.4% | [-31.0%, -13.0%] | yes |
| task state vs full history, opus-6hop, cache-aware dollars per solved task | task state vs full history (10 tasks) | +75.5% | [+65.1%, +85.2%] | yes |
| same-turn rule vs full history, 4-hop, list dollars per solved task | forced, same turn vs full history (40 tasks) | -3.1% | [-12.4%, +6.8%] | no |
| same-turn rule vs full history, 6-hop pooled, list dollars per solved task | forced, same turn vs full history (80 tasks) | -6.3% | [-10.3%, -1.9%] | yes |
| same-turn rule vs full history, 4-hop, cache-aware dollars per solved task | forced, same turn vs full history (40 tasks) | +71.4% | [+54.6%, +88.9%] | yes |
| same-turn rule vs full history, 6-hop pooled, cache-aware dollars per solved task | forced, same turn vs full history (80 tasks) | +133.6% | [+123.9%, +142.9%] | yes |
