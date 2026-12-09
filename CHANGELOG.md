# Changelog

This file lists every change to the benchmark's tasks, keys, records, grader and harness. Versions follow
[semantic versioning](https://semver.org); [CONTRIBUTING.md](CONTRIBUTING.md#versions) says what each part means for
scores. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [1.3.0] - 2026-12-09

### Changed

- Renamed the benchmark and technical report from OperatorBench V1 to **SellerBench v1** (`paper/SellerBench_v1.pdf`,
  `https://labs.usemate.ai/sellerbench`, `https://github.com/MateFrontier/sellerbench`), added the cover page, and
  updated the author list.
- Completed the registered `v5` four-arm real-merchant pilot and the `v6` two-fold out-of-merchant evaluation across all
  105 routine real stores (`paper/transfer_pilot_v5.json`, `paper/transfer_pilot_v6.json`,
  `protocols/TRANSFER_PILOT_V5_REAL_REGISTRATION.md`, `protocols/TRANSFER_PILOT_V6_REGISTRATION.md`).

## [1.2.0] - 2026-12-07

### Added

- The 7 December paper build: the training transfer pilot (section 6.7, Table 11) with its registrations
  (`protocols/TRANSFER_PILOT_V2_REGISTRATION.md` through V4), the pilot result data and the table generator.
- `protocols/TRANSFER_PILOT_V5_REGISTRATION.md`: the real-pack arm, registered 7 December 2026 before any v5
  rollout --- the same student and procedure as v4, trained on real merchant packs from newly cleared stores
  disjoint from every V1 evaluation split, with the false-void rate on genuine typed payments and cost per
  accepted workflow as guardrails. Results will be published as a dated update in the coming days, together
  with the twelve-operator human baseline (`protocols/HUMAN_BASELINE_PROTOCOL.md`).

### Changed

- The abstract now states the control's money-error movement (54.5%) next to the trained arm's, and states that
  strict task-level solves, the protocol's primary, do not separate (+2.9 points, -2.4 to +8.7). An earlier
  wording ("moves every metric by at most 1.4 points") was wrong for money errors and is withdrawn.
- The abstract's 91% baseline-miss sentence is qualified in place: most misses come from misreading store time,
  returns and payment policy, not fictitious records.
- The hard-split changelog note now reads "the other seven scored tasks" (was nine).

## [1.1.0] - 2026-12-04

### Added

- `sample/`: the fifty lowest-numbered dev tasks with their store records, under CC BY 4.0 for attribution
  and verification.
- `bank_v1_synth/MATCHED90_SELECTION.json`: the seeded rule that chose the synthetic comparison's 90 tasks
  (byte-identical to its committed digest).
- `analysis/tracks/PREREG_TRACKS_AMENDMENT_1.md` and `_2.md`: the marketing pre-registration's amendments,
  byte-identical to their committed digests.

### Changed

- Licence: data (questions, store records, answer keys, solution notes and documents) is under the
  OperatorBench Evaluation Licence: evaluation, benchmarking and research use are permitted, and using the
  data or answer keys to train or otherwise improve a machine-learning model requires a separate written
  licence from Mate. The `sample/` subset is CC BY 4.0. Code remains MIT.
- Paper: revised edition (same benchmark, same scores) with corrected wording, updated figures, genericised
  email display copy, and a more precise description of the key protocol and the licence scope (including model
  training).
- Adjudication verdicts are published with their reasoning; answer values stay private with the held-out keys.
- Published documents carry no merchant identifiers, store names or computed answer values; each split's
  commitment covers the frozen originals (the marketing pre-registration lives under `bank_v4_mkt/`).
- `bank_v4_mkt/DROPS.md`: the four pre-freeze drops and their reasons.
- Table 6 describes the K families as automated email flows Mate operates for partner brands; the
  extension-events, fingerprint, identity-vendor and form-capture rows cover families that are withdrawn or
  withheld; the under-evaluation F/J track reports F1, F2, F5, J1, J2 first, with F3, F6, J3, J4 withheld
  pending source-rights confirmation.

### Fixed

- `scripts/verify_commitment.py`: per-task salt support (a JSON mapping of task id to hex salt) beside the
  single-salt scheme; a sampled audit checks the revealed tasks.
- Harness (`harness/agent.py`): the patience counter for text-only turns resets after a turn with tool calls, and
  `submit_answer` replies with a shape error instead of ending the run when the answer is not an `answer` object.
- Four development refund keys (`d1007`, `d1014`, `d1031`, `d1038`): the gift-card refund alternative is
  a single joint `readings` entry covering the payment, store-credit and share fields together (independent
  per-field `also_accept` values could award credit to an inconsistent mix). The generator reproduces the
  distributed keys byte for byte.

## [1.0.0] - 2026-12-04

### Added

- A dev split with its answer keys, each task's meta (how it was drawn, and the record mechanisms that move
  its answer) and a solution note per task. Each store ships as one deterministic zip of its order records,
  and the stores behind the payout, dispute and fee tasks ship a second zip that adds the card processor's
  tables.
- The preview's synthetic benchmark (`preview/`): 150 tasks on 16 synthetic stores, with questions, store
  records and answer keys. We shared the preview privately with AI lab teams for review before V1. The paper
  uses its 96 tasks in the six families shared with the real stores as its synthetic reference.
- The paper, `paper/OperatorBench_V1.pdf`.
- A hidden test split, kept fully private: questions, store records, keys and seeds. Mate runs submitted
  models (a model endpoint, or an agent in the published harness) on it and on the real-store splits, and
  returns aggregate scores only.
- The store simulator and split builder (`generator/`), so anyone can rebuild every dev store, key and
  solution note from its seed. The dev seeds are in `tasks.json`. Store rates are drawn from per-store
  distributions measured on real stores (`generator/real_rates.json`, aggregate percentiles only).
- The harness behind the paper's API results (`harness/`): the agent loop, providers for Anthropic,
  OpenAI, xAI and Vertex AI, the macOS sandbox (each model-written script runs in its own process group and
  is killed after the run, so spawned processes cannot outlive it), batch runs and the grader. Settings
  come from environment variables (`CB_*`), with defaults that reproduce the paper's runs; the neutral
  system prompt is the default.
- Grading with joint readings: a key may list `readings`, alternatives that move several fields together.
  A run passes if it matches the truth (with any single-field `also_accept` value) or follows exactly one
  listed reading. The grader reports `reading` or `mixed_readings`.
- Provider retry waits do not count against the 60-minute limit for the providers that go through the
  harness's own request path; the Anthropic SDK's built-in retry waits are not excluded
  (`provenance/HARNESS_DIFF.md` records the same for the paper's runs). Each run's `result.json` records
  `seconds_lost_to_retries`, `max_seconds`, `system_variant` and `system_sha256`.
- `SHA256SUMS` for every file, and salted commitments in `commitments/` to the five splits the paper
  scores: the real-store hard cases, the randomly drawn real stores, the real marketing records, the
  scored sample of the hidden synthetic test split and the preview. Each was frozen before any evaluated run
  on it.
- `provenance/harness_runtime/`: the exact harness files that produced the paper's runs (four of the five
  digests match the `extras` recorded in every split's commitment file; `agent.py` differs only in an
  internal project name). `provenance/HARNESS_DIFF.md` documents the packaging-only differences
  from the released `harness/`; `grade.py` is byte-identical.
- RFC 3161 timestamp tokens (DigiCert, Sectigo) beside every commitment file, with
  `scripts/timestamp_commitments.py` to obtain and verify them.
- `bank_v3_routine/`: the routine split's pre-registration and its five amendments (1, 2, 2b, 3, 4), the
  build brief, the adjudication log, and the seeded draw with its drops and replacements. The published draw
  files omit store `merchant_id` and `name`; the commitment hashes cover the frozen originals.
- `analysis/tell_audit/`: the shortcut audit the paper's Section 4.6 describes (rule tells, keyword
  ablation, the 119-feature synthetic-vs-real classifier), with its results.
- `analysis/base_rates_v1/`: the base-rate pipeline the paper's Section 4.5 and Appendix E describe: every
  query, the gateway classes, the calibration tables and the proxy definitions with their biases.
- `REVIEW_RESPONSE_MAP.md`: the map from each reviewer criticism of the preview to the section of the paper
  that answers it.
- Tests (grader and joint readings, keys against solution notes, the preview's keys, generator
  determinism, harness, checksums) and CI.
- `DATACARD.md`, `CITATION.cff`, `CONTRIBUTING.md`, `SECURITY.md`, and issue templates for bugs, key
  disputes and task questions.
- `scripts/verify_commitment.py` for commitments, and `scripts/release_checks.py` for checksums,
  regeneration and solution notes.

### Changed from the preview

- Real-store tasks are drawn by pre-registered, seeded rules with no model in the loop.
- Every model runs in one harness with one neutral instruction.
- Keys are cross-family checked, adjudicated, logged and frozen before any evaluated run.
- The simulator is rebuilt, calibrated to measured base rates and released with its seeds.
- Statistics are task-level with intervals over tasks.

### Voided

- One task of the real-store hard split (frozen 2 December 2026). A blind re-derivation after the freeze
  found a second defensible reading of its question that changes graded fields. Its key was not changed: the
  task is voided for every model, and the paper reports the split over the other seven scored tasks, with the
  voided task as a sensitivity row.
