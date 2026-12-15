# Cache-aware dollars, simulated from the recorded traces

Not measured with caching enabled. See the docstring of `scripts/cache_dollars.py` for the model.

List rates used, US$ per million tokens (platform.claude.com/docs/en/about-claude/pricing, read 2026-12-15):

| model | input | 5-minute cache write | cache read | output |
|---|---|---|---|---|
| claude-opus-5-5 | 4 | 5 | 0.2 | 20 |
| claude-sonnet-5-5 | 2 | 2.5 | 0.1 | 10 |

Tokens per character fitted on full-history planner calls: claude-opus-5-5 0.398, claude-sonnet-5-5 0.395.

## Sonnet 5.5, 4-hop workload (`sonnet-4hop`)

| design | runs | success | $/run list | $/run cache | saving | $/success list | $/success cache | cached share of prompt | $/run as configured | $/success as configured |
|---|---|---|---|---|---|---|---|---|---|---|
| full history | 40 | 0.95 | 0.0546 | 0.0237 | 57% | 0.0575 | 0.0249 | 0.76 | 0.0239 | 0.0251 |
| summarised | 40 | 0.95 | 0.0740 | 0.0619 | 16% | 0.0779 | 0.0651 | 0.35 | 0.0675 | 0.0710 |
| retrieval | 40 | 0.97 | 0.0630 | 0.0355 | 44% | 0.0646 | 0.0364 | 0.60 | 0.0559 | 0.0574 |
| task state | 40 | 0.95 | 0.0602 | 0.0364 | 40% | 0.0634 | 0.0383 | 0.52 | 0.0527 | 0.0555 |

## Sonnet 5.5, 6-hop workload (2 seeds) (`sonnet-6hop`)

| design | runs | success | $/run list | $/run cache | saving | $/success list | $/success cache | cached share of prompt | $/run as configured | $/success as configured |
|---|---|---|---|---|---|---|---|---|---|---|
| full history | 80 | 0.97 | 0.1281 | 0.0418 | 67% | 0.1314 | 0.0429 | 0.84 | 0.0420 | 0.0431 |
| summarised | 80 | 0.86 | 0.1249 | 0.1085 | 13% | 0.1448 | 0.1258 | 0.29 | 0.1187 | 0.1376 |
| retrieval | 80 | 0.95 | 0.1300 | 0.0672 | 48% | 0.1368 | 0.0707 | 0.64 | 0.1298 | 0.1366 |
| task state | 80 | 0.95 | 0.1247 | 0.0736 | 41% | 0.1312 | 0.0775 | 0.54 | 0.1244 | 0.1309 |

## Sonnet 5.5, 6-hop workload, seed 0 (`sonnet-6hop-s0`)

| design | runs | success | $/run list | $/run cache | saving | $/success list | $/success cache | cached share of prompt | $/run as configured | $/success as configured |
|---|---|---|---|---|---|---|---|---|---|---|
| full history | 40 | 1.00 | 0.1278 | 0.0418 | 67% | 0.1278 | 0.0418 | 0.84 | 0.0420 | 0.0420 |
| summarised | 40 | 0.88 | 0.1253 | 0.1090 | 13% | 0.1432 | 0.1246 | 0.29 | 0.1192 | 0.1362 |
| retrieval | 40 | 0.95 | 0.1269 | 0.0657 | 48% | 0.1336 | 0.0691 | 0.64 | 0.1265 | 0.1331 |
| task state | 40 | 0.93 | 0.1290 | 0.0751 | 42% | 0.1395 | 0.0812 | 0.55 | 0.1288 | 0.1392 |

## Sonnet 5.5, 4-hop workload, the 10 tasks also run on Opus (`sonnet-4hop-first10`)

| design | runs | success | $/run list | $/run cache | saving | $/success list | $/success cache | cached share of prompt | $/run as configured | $/success as configured |
|---|---|---|---|---|---|---|---|---|---|---|
| full history | 10 | 1.00 | 0.0585 | 0.0249 | 57% | 0.0585 | 0.0249 | 0.76 | 0.0251 | 0.0251 |
| summarised | 10 | 1.00 | 0.0788 | 0.0660 | 16% | 0.0788 | 0.0660 | 0.35 | 0.0720 | 0.0720 |
| retrieval | 10 | 1.00 | 0.0693 | 0.0396 | 43% | 0.0693 | 0.0396 | 0.59 | 0.0633 | 0.0633 |
| task state | 10 | 1.00 | 0.0512 | 0.0347 | 32% | 0.0512 | 0.0347 | 0.45 | 0.0446 | 0.0446 |

## Sonnet 5.5, 6-hop workload, the 10 tasks also run on Opus (`sonnet-6hop-first10`)

| design | runs | success | $/run list | $/run cache | saving | $/success list | $/success cache | cached share of prompt | $/run as configured | $/success as configured |
|---|---|---|---|---|---|---|---|---|---|---|
| full history | 10 | 1.00 | 0.1279 | 0.0417 | 67% | 0.1279 | 0.0417 | 0.84 | 0.0419 | 0.0419 |
| summarised | 10 | 0.80 | 0.1276 | 0.1109 | 13% | 0.1595 | 0.1387 | 0.29 | 0.1213 | 0.1517 |
| retrieval | 10 | 0.90 | 0.1002 | 0.0556 | 44% | 0.1113 | 0.0618 | 0.60 | 0.0968 | 0.1075 |
| task state | 10 | 0.90 | 0.1321 | 0.0774 | 41% | 0.1468 | 0.0860 | 0.54 | 0.1320 | 0.1467 |

## Opus 5.5, 4-hop workload, first 10 tasks (`opus-4hop`)

| design | runs | success | $/run list | $/run cache | saving | $/success list | $/success cache | cached share of prompt | $/run as configured | $/success as configured |
|---|---|---|---|---|---|---|---|---|---|---|
| full history | 10 | 1.00 | 0.1550 | 0.0593 | 62% | 0.1550 | 0.0593 | 0.80 | 0.0598 | 0.0598 |
| summarised | 10 | 1.00 | 0.1596 | 0.1342 | 16% | 0.1596 | 0.1342 | 0.34 | 0.1466 | 0.1466 |
| retrieval | 10 | 0.90 | 0.1408 | 0.0795 | 44% | 0.1564 | 0.0884 | 0.61 | 0.1293 | 0.1437 |
| task state | 10 | 1.00 | 0.1181 | 0.0853 | 28% | 0.1181 | 0.0853 | 0.40 | 0.1070 | 0.1070 |

## Opus 5.5, 6-hop workload, first 10 tasks of seed 0 (`opus-6hop`)

| design | runs | success | $/run list | $/run cache | saving | $/success list | $/success cache | cached share of prompt | $/run as configured | $/success as configured |
|---|---|---|---|---|---|---|---|---|---|---|
| full history | 10 | 1.00 | 0.2753 | 0.0898 | 67% | 0.2753 | 0.0898 | 0.84 | 0.0902 | 0.0902 |
| summarised | 10 | 0.70 | 0.2730 | 0.2358 | 14% | 0.3899 | 0.3368 | 0.31 | 0.2578 | 0.3683 |
| retrieval | 10 | 1.00 | 0.2248 | 0.1180 | 48% | 0.2248 | 0.1180 | 0.64 | 0.2160 | 0.2160 |
| task state | 10 | 1.00 | 0.2056 | 0.1576 | 23% | 0.2056 | 0.1576 | 0.33 | 0.2034 | 0.2034 |

## Sonnet 5.5, 4-hop, separate-turn rule (`forced-sep-4hop`)

| design | runs | success | $/run list | $/run cache | saving | $/success list | $/success cache | cached share of prompt | $/run as configured | $/success as configured |
|---|---|---|---|---|---|---|---|---|---|---|
| forced, separate turn | 40 | 1.00 | 0.0689 | 0.0494 | 28% | 0.0689 | 0.0494 | 0.40 | 0.0626 | 0.0626 |

## Sonnet 5.5, 6-hop seed 0, separate-turn rule (`forced-sep-6hop-s0`)

| design | runs | success | $/run list | $/run cache | saving | $/success list | $/success cache | cached share of prompt | $/run as configured | $/success as configured |
|---|---|---|---|---|---|---|---|---|---|---|
| forced, separate turn | 40 | 1.00 | 0.1712 | 0.1184 | 31% | 0.1712 | 0.1184 | 0.43 | 0.1728 | 0.1728 |

## Sonnet 5.5, 4-hop, same-turn rule (`forced-same-4hop`)

| design | runs | success | $/run list | $/run cache | saving | $/success list | $/success cache | cached share of prompt | $/run as configured | $/success as configured |
|---|---|---|---|---|---|---|---|---|---|---|
| forced, same turn | 40 | 0.97 | 0.0544 | 0.0417 | 23% | 0.0557 | 0.0427 | 0.34 | 0.0496 | 0.0509 |

## Sonnet 5.5, 6-hop (2 seeds), same-turn rule (`forced-same-6hop`)

| design | runs | success | $/run list | $/run cache | saving | $/success list | $/success cache | cached share of prompt | $/run as configured | $/success as configured |
|---|---|---|---|---|---|---|---|---|---|---|
| forced, same turn | 80 | 0.96 | 0.1185 | 0.0965 | 19% | 0.1231 | 0.1002 | 0.27 | 0.1200 | 0.1246 |

## Sonnet 5.5, 6-hop seed 0, same-turn rule (`forced-same-6hop-s0`)

| design | runs | success | $/run list | $/run cache | saving | $/success list | $/success cache | cached share of prompt | $/run as configured | $/success as configured |
|---|---|---|---|---|---|---|---|---|---|---|
| forced, same turn | 40 | 0.97 | 0.1193 | 0.0972 | 19% | 0.1224 | 0.0997 | 0.26 | 0.1208 | 0.1239 |
