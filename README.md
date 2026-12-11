<p align="center">
  <img src="figures/sellerbench_banner.jpg" width="100%" alt="SellerBench v1 — What drives a sale in the $7 trillion ecommerce market?">
</p>

# SellerBench v1

Rory Garton-Smith, Harry Dixon, Cody George, Elliot Rampono, Fletcher Ehlers, Sofia DeMay, Ashley Volpert, Brod
Rampono, Josh Bode, Paul Lanyon · Mate Labs, Checkmate Intelligence Inc.

<p>
  <a href="paper/SellerBench_v1.pdf"><img src="https://img.shields.io/badge/Paper-SellerBench_v1.pdf-05070b?style=flat-square&labelColor=05070b&color=f47230" alt="Paper PDF"></a>
  <a href="https://labs.usemate.ai/sellerbench"><img src="https://img.shields.io/badge/Leaderboard-labs.usemate.ai%2Fsellerbench-05070b?style=flat-square&labelColor=05070b&color=2e94d6" alt="Leaderboard"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/Code-MIT-05070b?style=flat-square&labelColor=05070b&color=5b738f" alt="MIT License"></a>
  <a href="sample/README.md"><img src="https://img.shields.io/badge/Sample_Split-CC_BY_4.0-05070b?style=flat-square&labelColor=05070b&color=f3bf9f" alt="CC BY 4.0"></a>
</p>

Are frontier agents ready for real stores? We gave the same four frontier agents, one per lab, the same six business
questions on synthetic stores and on randomly drawn real ones, in one harness with one neutral instruction, and a
synthetic score does not forecast a real one: two agents tied at 81% on the calibrated simulator solve 72% and 73% on
real stores, while the 71% simulator agent leads the real split at 87%. On the hardened real-store split, where a
store's records say things that did not happen, the best of the four frontier agents solves 24% of runs (5 of 21 runs:
seven tasks, three runs each). The [paper](paper/SellerBench_v1.pdf) has every model and split.

SellerBench tests whether an AI agent can do an online store's back-office work from the store's own records:
month-end finance, operations, customers and support. Each task gives the agent one store's exported records as CSV
files and asks a business question with an exact answer.

A task counts as **solved only if every field of the answer is right**: money to the cent, percentages to 0.01
points, counts and yes/no answers exactly. We also report the share of fields right.

<p align="center">
  <img src="figures/anatomy_of_a_task.png" width="100%" alt="Anatomy of a SellerBench task: The Pack, The Question, The Sandbox, and The Grader">
</p>

<p align="center">
  <img src="figures/real_records_vs_reality.png" width="100%" alt="Real store record discrepancies: Paid with no money in, Fulfilled never scanned, Changed after checkout, Approved never collected">
</p>

This repository holds what anyone can run and check: a synthetic dev split, the preview's synthetic benchmark, the
store simulator, the harness and the grader. The real-store splits and the marketing track (email A/B tests, subject
lines and open rates on real records) are never released. Mate runs submitted models on them and returns aggregate
scores.

## Results

<p align="center">
  <img src="figures/sim_to_real.png" width="54%" alt="Solve rates on synthetic and real stores">
  <img src="figures/hard_tasks.png" width="44%" alt="Hardened real-store tasks heatmap across four frontier models">
</p>

The same four agents, the same business questions, the same sandbox. Synthetic stores come from the V1 calibrated
simulator and the earlier preview benchmark; randomly drawn real stores get the same six month-end questions; hard
cases are real-store tasks where the records say something that did not happen.

![Task-level solve rate for every model on every split, with 95% intervals](figures/every_split.png)

Every model on every split the paper scores, with 95% intervals over tasks. Hollow markers are models that filtered or
checked that split.

### What real customers and marketing flows do

Mate's email, automated-flow and storefront records show what no simulator produces, and what frontier models cannot predict.

<p align="center">
  <img src="figures/marketing_flows.png" width="100%" alt="916 live automated marketing flows across 30 partner brands">
</p>

<p align="center">
  <img src="figures/product_imagery_study.png" width="100%" alt="One product, every kind of main image: add-to-cart differences across 5,344 products at 449 stores">
</p>

<p>
<img src="figures/machine_opens.png" width="49%" alt="Two thirds of recorded email opens are machines, by mailbox provider">
<img src="figures/ab_winners.png" width="49%" alt="Counting only human opens changes the winner of real subject-line A/B tests">
<img src="figures/predict_customers.png" width="49%" alt="Frontier models predict which real subject line, send time or image won about as often as a coin flip">
<img src="figures/send_time.png" width="49%" alt="Open rate by send hour on real emails">
</p>

## What is in this release

The benchmark has three splits, and this repository adds the preview. Only the dev split's and the preview's
keys are public.

| Split | What it is | In this repository | Who scores it |
|---|---|---|---|
| Dev | Synthetic stores from our store simulator | Questions, store records, answer keys and a solution note per task | You, with `harness/grade.py` |
| Preview | The synthetic benchmark we shared privately with AI lab teams for review before V1. The paper's synthetic reference | Questions, store records and answer keys. [preview/README.md](preview/README.md) | You, with `harness/grade.py` |
| Hidden test | Synthetic stores from the same simulator as the dev split, built from secret seeds | Nothing. Its questions, store records and keys stay private | Mate runs submitted models. Aggregate scores only |
| Real-store | Tasks on the records of real online stores, and the marketing track on Mate's own email records | Nothing. The paper describes these splits; we never release them | Mate runs submitted models. Aggregate scores only |

<!-- release:summary -->
| Released | Tasks | Stores | Answer fields |
|---|---|---|---|
| Dev split | 500 | 41 (seeds 1001–1041) | 4,038 |
| Preview | 150 (96 in the paper's matched families) | 16 | 1,304 |

| Track | Dev tasks | Families |
|---|---|---|
| Finance | 254 | `card_approvals`, `disputes_quarter`, `effective_fee_rate`, `monthly_close`, `payout_reconciliation`, `refunds_scorecard`, `sales_tax` |
| Operations | 82 | `sale_review`, `ship_speed` |
| Customers and growth | 82 | `new_vs_returning`, `welcome_codes` |
| Support | 82 | `support_a`, `support_b` |
<!-- /release:summary -->

The repository also holds:

- `generator/`: the store simulator and the split builder, `build21.py`. It rebuilds every dev store, question, key
  and solution note from the store's seed. Each store draws its rates from per-store distributions measured on real
  stores; `generator/real_rates.json` holds only those distributions' percentiles, with no store-level value.
- `harness/`: the agent harness behind the paper's API results. One agent loop, providers for Anthropic, OpenAI, xAI
  and Vertex AI (Gemini and partner models), a sandbox for model-written code, and the grader.
- `paper/SellerBench_v1.pdf`: the paper.
- `sample/`: the fifty lowest-numbered dev tasks with their store records, under CC BY 4.0 for attribution
  and verification.
- `SHA256SUMS`: a checksum for every file. `commitments/`: salted commitments to the hidden splits, each with RFC 3161
  timestamp tokens from two authorities (`.tsr`, verified by `scripts/timestamp_commitments.py`).
- `provenance/`: the exact harness files that produced the paper's runs, matching every commitment's recorded digests,
  and `HARNESS_DIFF.md` against the released harness.
- `bank_v3_routine/`: the routine split's pre-registration, amendments, build brief, adjudication log and seeded draw.
- `analysis/`: the shortcut audit and the base-rate pipeline (queries, gateway classes, calibration tables).
- `REVIEW_RESPONSE_MAP.md`: each reviewer criticism of the preview and the section of the paper that answers it.
- [DATACARD.md](DATACARD.md): how the data is made, what it holds, what it is for and where it falls short.

No real store, customer or brand is in this repository. Everything under `dev/` and `preview/` is generated by a store
simulator.

## Layout

```
tasks.json                                    every dev task: id, split, store, track, family, answer fields
dev/stores/<store>.zip                        a store's records: CSV tables and a README.md data dictionary
dev/stores/<store>_payments.zip               the same records plus the card processor's payouts, balance
                                              transactions and disputes, for the payout, dispute and fee tasks
dev/tasks/<task>/question.md                  the question the agent gets
dev/tasks/<task>/prompt_for_chat_apps.md      the same question, with instructions for chat apps
dev/tasks/<task>/task.json                    the task's store zip and answer fields
dev/tasks/<task>/key/answer_key.json          the answer key
dev/tasks/<task>/key/meta.json                how the task was drawn, and the record mechanisms that move its answer
dev/tasks/<task>/SOLUTION.md                  the answer, what each mechanism changes, and orders that carry it
preview/README.md                             what the preview is, and how to rescore the paper's synthetic numbers
preview/tasks.json                            every preview task; `matched` marks the paper's six shared families
preview/stores/<store>.zip                    a preview store's records
preview/tasks/<task>/question.md              the question, as the paper's runs got it
preview/tasks/<task>/prompt_for_chat_apps.md  the same question, with instructions for chat apps
preview/tasks/<task>/task.json                the task's store zip and answer fields
preview/tasks/<task>/key/answer_key.json      the answer key
sample/                                       the fifty lowest-numbered dev tasks, under CC BY 4.0
paper/SellerBench_v1.pdf                      the paper
figures/<chart>.png                           the charts in this README, from the paper
generator/  harness/  scripts/  tests/  commitments/  provenance/
bank_v3_routine/  analysis/  REVIEW_RESPONSE_MAP.md
```

## Quick start

You need Python 3.11 or newer.

```
git clone https://github.com/MateFrontier/sellerbench && cd sellerbench
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
python scripts/release_checks.py checksums     # every file matches SHA256SUMS
python -m pytest -q                            # grader, keys and notes, determinism and harness tests
```

Run a model on a dev task:

```
export ANTHROPIC_API_KEY=...
python harness/run.py --model claude-opus-5-5 --questions d1019_monthly_close --trial 1
```

Run the same model on a preview task with `--bank preview/tasks` (or `CB_TASKS_DIR=preview/tasks`):

```
python harness/run.py --model claude-opus-5-5 --bank preview/tasks --questions s001_monthly_close --trial 1
```

The run's answer, transcript and grade land in `runs/<model>/<task>/trial1/`. `gpt-*` models need `OPENAI_API_KEY`,
`grok-*` models need `XAI_API_KEY`, and `gemini-*` models run on Vertex AI with your Google Cloud login and
`CB_GCP_PROJECT`. `harness/batch.py` runs many tasks and trials in parallel.

Every model gets the same system prompt, two tools (`run_python`, and `submit_answer` once), at most 70 tool calls and
60 minutes. Time lost to the provider (failed calls and back-off after rate limits, timeouts and server errors) does
not count against the 60 minutes; each run's `result.json` records it as `seconds_lost_to_retries`. On macOS, model-written code runs under `sandbox-exec` with no network and no writes outside the run's
folder. Elsewhere, run the harness in a container or VM with no network and set `CB_SANDBOX=none`.

Grade any answer against a dev or preview key:

```
python harness/grade.py dev/tasks/d1019_monthly_close/key/answer_key.json answer.json
```

The grader prints `passed`, `score` (the share of fields right), `right`, `of` and a `detail` row per field. Where a
question allows a second defensible reading, the key accepts it: `also_accept` for one field, or a joint reading under
`readings` that moves several fields together. A joint reading passes only as a whole: every field it lists takes its
value and every other field matches the truth. An answer that mixes readings fails, and the grader names the readings
in `mixed_readings`; an answer that passes through a reading names it in `reading`.

To run a task in a chat app, upload the store's zip (the task's `task.json` names it), paste
`prompt_for_chat_apps.md`, and grade the JSON the model returns with `harness/grade.py`.

Rebuild stores, keys and notes from their seeds, and compare them with the release byte for byte:

```
python scripts/release_checks.py regenerate --worlds 1019 1040
python scripts/release_checks.py regenerate --all
python generator/build21.py --split dev --worlds 1019 --out regenerated/dev   # the generator's raw output
```

The preview's stores came from an earlier version of the simulator, so this generator does not rebuild them. Their
checksums are in `SHA256SUMS`.

| Variable | Default | What it does |
|---|---|---|
| `CB_TASKS_DIR` | `dev/tasks` | The folder of task folders `run.py` reads (`preview/tasks` for the preview) |
| `CB_RUNS_DIR` | `runs` | Where runs go |
| `CB_SYSTEM_PROMPT` | `neutral` | `neutral` is the paper's prompt. `hinted` adds that the records are messy (an ablation) |
| `CB_CLAUDE_EFFORT`, `CB_OPENAI_EFFORT` | `max` | Effort for Claude and OpenAI models |
| `CB_GCP_PROJECT` | `GOOGLE_CLOUD_PROJECT` | The Google Cloud project billed for Vertex AI |
| `CB_SANDBOX` | `macos` on macOS | `none` runs model code without a sandbox: only in a container or VM |
| `CB_SANDBOX_PYTHON` | the harness's Python | The Python that runs model code. It needs pandas, numpy and duckdb |

## Get a score on the hidden splits

The hidden test split and the real-store splits never leave Mate. We run your model on them for you:

1. Check that your model works in the harness on the dev split. For example,
   `python harness/run.py --model <model> --questions d1019_monthly_close` must finish and grade.
2. Send us one of these through https://labs.usemate.ai/contact:
   - **A model endpoint**: an API that one of the harness's providers can call (the Anthropic Messages API, the OpenAI
     Responses API, an OpenAI-compatible chat-completions endpoint with tool calls, or Vertex AI), with access for the
     scoring runs.
   - **An agent that runs in the published harness**: a provider class for `harness/agent.py` with the same methods as
     the built-in ones (`start`, `turn`, `tool_results`, `nudge`).
3. We run it with `harness/run.py` on the hidden test split and the real-store splits, with the same prompt, tools,
   limits, sandbox and number of trials as the models in the paper.

We return the solve rate and the share of fields right, for each split and per track. We never return per-task or
per-field results: they would let anyone search for the keys. We score each model version and setting once.

Why the test split is private too: the generator is public, and Python's random number generator can in principle be
reconstructed from enough of its outputs. A published test store could therefore leak its own keys. Test stores use
secret seeds, and their tasks have opaque ids.

## Report a key error

Open a [key dispute](https://github.com/MateFrontier/sellerbench/issues/new?template=key_dispute.yml) for a dev
or preview task. Give the task, the field, your value, your reading of the question, and the records that decide it.
We reply on the issue. If a dev key is wrong, we fix the generator, which computes every dev key, and release the
corrected key with a CHANGELOG entry. If a preview key is wrong, the CHANGELOG names the task and the field and says
how the fix moves the paper's synthetic numbers. Hidden test and real-store tasks are never published. Their salted
commitments are in `commitments/`, and we never change a committed key.

Found a leaked key or secret, or real personal data? Follow [SECURITY.md](SECURITY.md).

## Rules for reporting a score

- Say which split. Dev and preview keys are public, so a dev or preview score is a development number, not a
  held-out one.
- One run per task per trial. No hints, no retries against a key, no reading other runs.
- Report the solve rate over all tasks of the split and per track, and the share of fields right, with the model,
  harness, settings, date and kit version.

## Versions and checksums

Releases follow [semantic versioning](https://semver.org): [CONTRIBUTING.md](CONTRIBUTING.md#versions) says what
each part means for scores. Each release rewrites `SHA256SUMS`, which lists every file in the repository except itself.
Check a copy with `python scripts/release_checks.py checksums`, `sha256sum -c SHA256SUMS` (Linux) or
`shasum -a 256 -c SHA256SUMS` (macOS).

## Cite

```
@misc{matelabs2026sellerbench,
  title        = {SellerBench v1: Are Frontier Agents Ready for Real Stores?},
  author       = {Garton-Smith, Rory and Dixon, Harry and George, Cody and Rampono, Elliot and Ehlers, Fletcher and
                  DeMay, Sofia and Volpert, Ashley and Rampono, Brod and Bode, Josh and Lanyon, Paul},
  organization = {Mate Labs, Checkmate Intelligence Inc.},
  year         = {2026},
  url          = {https://labs.usemate.ai/sellerbench}
}
```

[CITATION.cff](CITATION.cff) holds the same reference for GitHub's "Cite this repository" button.

## License

Data (questions, store records, answer keys, solution notes) is under the SellerBench Evaluation Licence:
evaluation, benchmarking and research use are permitted, and using the data or answer keys to train or
otherwise improve a machine-learning model requires a separate written licence from Mate. A 50-task sample
(`sample/`) is CC BY 4.0. Code: MIT. See [LICENSE](LICENSE).

Questions, results for the leaderboard, or a model evaluation on the hidden splits: https://labs.usemate.ai/contact
