# cost-aware-memory

Instrumentation and memory designs for LLM agents, compared on **success
against token budget** with per-source cost attribution and a citation guard
so that cheaper never silently means less grounded.

Paper: *Report the Bill: Success Against Token Budget for Four Agent Memory
Designs*, https://doi.org/10.5281/zenodo.25231129
(this DOI always points to the latest version)

Code, traces and analysis scripts for the preprint (Hesam Abbaszadi,
December 2026). See [Reproducing every table](#reproducing-every-table),
[Licence](#licence) and [Citing](#citing) below.

## What is here

```
src/cam/
  schema.py        trace records: CallRecord (per model call, with provenance spans), RunRecord
  pricing.py       first-party Claude list prices; token counts are the primary metric
  llm.py           AnthropicBackend (official SDK) and MockBackend (scripted oracle, no key needed)
  agent.py         one fixed planner loop for every design; records tokens, cost, spans, progress
  memory/          full_history, summarised, retrieval (BM25 store), task_state
  tasks/           synthetic long-horizon lookup tasks over verbose business records
  guard.py         citation guard: cited docs must have been read; the source doc must be cited
  runner.py        design x task grid -> runs/<name>/{runs,calls}.jsonl, resumable
  analysis.py      success-vs-budget curves, prompt share by source, results.md + plots
  cli.py           cam gen-tasks | run | analyse | smoke
configs/           pilot.yaml (40 tasks x 4 designs), pilot-long.yaml (6 hops, 15 orders), confirm-opus-*.yaml, ablation-forced-*.yaml, smoke-api.yaml
tests/             23 tests, all on the mock backend
scripts/           preprint analyses: cache-aware dollars, failure split, bootstrap intervals, paper tables
docs/research/     related-work notes, every run's results, failures and gzipped call traces
docs/research/preprint-2026-12/   outputs of scripts/ (the numbers behind the preprint's new tables)
paper/             LaTeX source of the preprint, figure script, Makefile
```

## Quick start

```bash
pip install -e ".[dev]"
python -m pytest -q          # 23 tests, no network
cam smoke -n 3               # full pipeline on the mock oracle, writes runs/smoke/results.md
cam gen-tasks -n 1           # inspect a generated task and its ground-truth chain
```

With an API key in the environment as `CAM_ANTHROPIC_API_KEY` (Claude Code cloud environments reserve and drop the name `ANTHROPIC_API_KEY`; locally either name works):

```bash
cam run --config configs/smoke-api.yaml                      # 5 tasks x 4 designs, a few dollars
cam run --config configs/pilot.yaml --model claude-sonnet-5-5  # the 4-hop pilot on a cheaper model
cam run --config configs/pilot-long.yaml                       # the long-horizon pilot (6 hops, 15 orders)
cam analyse runs/pilot-h4
```

Runs are resumable: re-running the same config skips (task, design, model, seed)
tuples already in `runs.jsonl`.

Planner calls use prompt caching by default (`prompt_cache: true` in the
config; set it to `false` to reproduce the uncached dollar figures of the runs
recorded before 2026-10-30). The backend sends an automatic cache breakpoint
plus one on the system prompt; cache reads and writes come back in `usage`
and are priced by `cam.pricing`, so dollars change while token counts, the
primary metric, do not. Every run recorded in `docs/research` was made with
caching off. `scripts/cache_dollars.py` simulates what the same calls would
cost with caching on: full history, the only design whose prompt is an
unchanged prefix of the previous call, saves 57 to 67%; the designs that
rewrite part of the prompt save 13 to 48% under an ideal breakpoint and less
under the breakpoints the backend actually sends. These are simulated, not
measured.

## The measurement

For every model call the harness records input, cache-write, cache-read and
output tokens, latency, dollars, the model's stop reason, the change in task
progress, and a list of **spans**: each contiguous piece of the prompt labelled
by what put it there (`system`, `task`, `assistant`, `tool_output`,
`self_note`, `summary`, `retrieval`, `state`, `stub`, `rule`). Span tokens are
apportioned from the call's prompt tokens by character share, and labelled as
an estimate; exact per-span counts via `count_tokens` can be added later.

A run succeeds only if the answer matches ground truth **and** passes the
citation guard. The success-against-budget curve for a design is the fraction
of tasks solved within B total tokens, for B on a log grid. Running once with
a generous cap and evaluating at every B afterwards is equivalent to running
under each cap, because the loop stops at the answer.

## The designs

All four sit behind one interface (`cam.memory.base.MemoryDesign`) and one
planner loop; only `build()` differs.

| design | what the planner sees | extra model calls |
|---|---|---|
| full_history | the whole transcript | none |
| summarised | last k exchanges verbatim, older ones folded into a running summary | summariser (charged to the design) |
| retrieval | the agent's own turns, tool outputs replaced by stubs, plus top-k BM25 chunks pulled from a store of past outputs | none |
| task_state | the agent's notes as a state block next to the task, raw outputs only for the last k exchanges | none |
| task_state_forced | task_state plus a per-turn rule naming unnoted reads and demanding a `note` first (ablation) | none |
| task_state_forced_sameturn | the same rule worded to ask for the note in the same turn as the next call (ablation) | none |

## The task family

`records`: a workspace of customers, orders, products and warranty policies
(240 documents by default), each padded with distractor lines. A four-hop
task asks for the warranty period of the product in a customer's most recent
order, identified by email. Ground truth, the document chain and the source
document are known by construction, so grading is exact and the guard can
check provenance. Tools: `search`, `read`, `note`, `answer`.

Two knobs set the horizon. `hops` runs from 2 to 6: the 5-hop chain continues
from the policy to the regional warranty addendum for the customer's region
(which overrides the base period), and the 6-hop chain from the addendum to
the service centre that handles its claims (the answer is the centre's claims
window in days). `orders_per_customer` gives the target customer exactly that
many orders, listed by id on the customer record without dates, so the agent
must read every one to find the most recent. `configs/pilot-long.yaml` uses 6
hops and 15 orders: about 20 documents on the ground-truth path. Answers that
could be read off an earlier document are excluded by construction (the
addendum period differs from the base period, the centre's window from the
policy's).

The family is deliberately simple. The question under study is what the
memory layer does to cost at constant success, not whether the model can do
the lookups. A tau-bench adapter is the planned second family.

## Reproducing every table

No API key is needed: every number in the preprint is computed from the
recorded traces in `docs/research/*/runs.jsonl` and `calls.jsonl.gz`.

```bash
pip install -e ".[dev]" numpy
cd paper
make tables      # runs the four scripts below, writes paper/figures/tab_*.tex
make figures     # Figures 1 and 2
make             # tables, figures and main.pdf (needs pdflatex and the AAAI-27 kit files in paper/)
```

`make tables` runs, in order:

```bash
python scripts/cache_dollars.py    # simulated cache-aware dollars per run -> docs/research/preprint-2026-12/cache_dollars*.{jsonl,md}
python scripts/failure_split.py    # every failed run classified          -> failure_split.{json,md}
python scripts/bootstrap_ci.py     # 95% bootstrap intervals, 10,000 resamples, fixed seed -> bootstrap.{json,md}
python scripts/paper_tables.py     # the LaTeX tables
```

| table in the preprint | computed by | from run directories (under `docs/research/`) | config that produced the runs |
|---|---|---|---|
| 1 per-design summary | `paper_tables.py` (`tab_summary.tex`) | `pilot-h4-sonnet`, `pilot-long-sonnet`, `pilot-long-sonnet-s1` | `configs/pilot.yaml` (with `--model claude-sonnet-5-5`), `configs/pilot-long.yaml`, `configs/pilot-long-s1.yaml` |
| 2 prompt share by source | `cam analyse <run dir>` (the `prompt_share_by_source` rows of `results.json`); transcribed into `main.tex` | `pilot-h4-sonnet`, `pilot-long-sonnet-pooled` | as Table 1 |
| 3 success within a budget | `paper_tables.py` (`tab_budget.tex`) | as Table 1 | as Table 1 |
| 4 failures, with the guard split | `failure_split.py`, `paper_tables.py` (`tab_failures.tex`) | all eleven run directories | all configs below |
| 5 note calls and re-reads | transcribed from `pilot-long-sonnet/comparison.md` and `confirm-opus.md` | `pilot-*`, `confirm-opus-*` | as Tables 1 and 6 |
| 6 Sonnet and Opus on the same ten tasks | `paper_tables.py` (`tab_opus.tex`) | `pilot-long-sonnet`, `confirm-opus-long` | `configs/pilot-long.yaml`, `configs/confirm-opus-long.yaml` |
| 7 forced-note ablation | `paper_tables.py` (`tab_forced.tex`) | `ablation-forced-h4`, `ablation-forced-long`, `ablation-forced-sameturn-h4`, `ablation-forced-sameturn-long`, `ablation-forced-sameturn-long-s1`, plus Table 1's | `configs/ablation-forced-*.yaml` |
| 8 differences against full history | `bootstrap_ci.py`, `paper_tables.py` (`tab_compare.tex`) | as Tables 1, 6 and 7 | as above |
| 9 cache policies (appendix) | `cache_dollars.py`, `paper_tables.py` (`tab_cache_policy.tex`) | as Tables 1, 6 and 7 | as above |
| 10 notes, re-reads, largest prompt (appendix) | transcribed from `ablation-forced-note.md` | `ablation-forced-*` | `configs/ablation-forced-*.yaml` |

Each run directory holds the exact `config.yaml` it was run with. Tables 2, 5
and 10 are transcribed from the per-run reports rather than generated; the
reports themselves are regenerated by `cam analyse <run dir>`.

Re-running the experiments themselves needs an API key and costs about US$92
at list prices: `cam run --config configs/<name>.yaml`, then
`cam analyse runs/<name>`. Model outputs are not deterministic, so a re-run
will not reproduce the traces token for token.

## Licence

Code (`src/`, `scripts/`, `tests/`, `configs/`, `paper/figures.py`,
`paper/Makefile`) is under the MIT licence, see `LICENSE`. The traces and
reports under `docs/research/` and the paper text and figures under `paper/`
are under CC BY 4.0, see `LICENSE-DATA.md`. `paper/aaai2027.sty` and
`paper/aaai2027.bst` come from the AAAI-27 author kit and keep their own
terms.

## Citing

How to cite: use `CITATION.cff`, or:

> Hesam Abbaszadi. Report the Bill: Success Against Token Budget for Four
> Agent Memory Designs. Preprint, December 2026.
> https://doi.org/10.5281/zenodo.25231129

## Status

- [x] instrumentation schema, pricing, tracer
- [x] four memory designs, planner loop, citation guard
- [x] synthetic task family with ground truth
- [x] runner with resume, analysis with plots
- [x] mock backend; tests green; mock smoke run green
- [x] API smoke run on Opus 5.5 (docs/research/smoke-api)
- [x] related-work notes on the 2026 literature
- [x] 4-hop pilot on Sonnet 5.5 (docs/research/pilot-h4-sonnet)
- [x] 6-hop pilot (two seeds), Opus confirmation, forced-note ablation
- [x] preprint with cache-aware dollars (simulated), failure split and bootstrap intervals
- [ ] second provider, more seeds, single-factor horizon ablation, runs with caching enabled
