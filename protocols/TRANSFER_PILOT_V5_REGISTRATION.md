# Transfer pilot v5: registration (amendment 5 to TRANSFER_TEST_PROTOCOL.md)

Registered 7 December 2026, before any v5 training-set assembly, rollout, training run, or evaluation run. Its
SHA-256 and the hashes of every code and prompt file it names will be recorded in `transfer_v5/REGISTRATION.sha256`
at first rollout, as in v2--v4.

## Why v5 follows v4

V4 showed that training the student on its own grader-passed runs over synthetic stores passes the synthetic
training check and lifts real-store field accuracy, without separating strict task-level solves (§6.7 of the
paper). The reviewers' open question --- and the protocol's lab-side configuration --- is whether training on
**real merchant records** does more. V5 is that arm: same student, same procedure, real-pack training data,
fresh merchants held out.

## Design

| Part | Choice |
|---|---|
| Student (`A0`) | `Qwen/Qwen3.6-27B` (dense 27.8B, bf16), thinking enabled --- identical to v4, for comparability |
| `A1R` | `A0` + dense LoRA trained by the identical on-policy rejection-sampling procedure as v4's `A1`, but rollouts run over **real training-range merchant packs** (`bank_transfer_real_train`) under `SYSTEM_NEUTRAL` only --- no simulator-derived verification rules, so the measured signal is the real records' |
| `A2` (`CTL`) | The v4 control arm (unrelated-domain, matched optimizer steps and supervised tokens per step), re-used where its seeds allow and otherwise re-run identically |
| Real training stores | Newly cleared merchants, disjoint from every V1 evaluation split (routine, hardened, tracks) and from the base-rate held-out pool; drawn under a pre-registered, seeded rule |
| Primary test | Real stores: the routine split (105 frozen tasks) **and** a fresh-merchant real test set (`bank_transfer_real_test`), both frozen before any v5 evaluation run |
| Primary result | `A1R - A2` in task-level solve rate, on each real test set |
| Guardrails | Mean field score; material money-error rate; **false-void rate on genuine typed payments** (fields where the status-trusting answer is right); cost per accepted workflow; the v4 synthetic training check re-run on `A1R` |

## Training procedure

Symmetric with v4 (32 optimizer steps, matched supervised tokens per step, 2 seeds per trained arm), with rollouts
replacing synthetic training-range stores with `bank_transfer_real_train` packs under `SYSTEM_NEUTRAL`. Grader-passed
runs only, single submission, blind checkpoint codes, one run per checkpoint per task on the test sets.

## Human baseline

Run alongside v5 under `HUMAN_BASELINE_PROTOCOL.md`: twelve operators, the same packs and questions, the same
no-asking rule, plus a second arm where operators may ask for evidence. Results will be published with v5's.

## Publication

Both v5 and the human baseline will be published as a dated update to the paper and the release in the coming
days, with run ledgers, checkpoint hashes and the paired statistics, under the same blind-key rules as V1.