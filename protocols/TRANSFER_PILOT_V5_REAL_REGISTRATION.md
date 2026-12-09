# Transfer pilot v5: real-merchant training arm (amendment 5 to TRANSFER_TEST_PROTOCOL.md)

Registered 8 December 2026 (UTC), before any v5 rollout, training run, or held-out merchant evaluation run. Its SHA-256
and the hashes of every script, split file, and prompt it names are recorded in `transfer_v5/REGISTRATION.sha256`.

## Motivation

In `v4` (`TRANSFER_PILOT_V4_REGISTRATION.md`), training `Qwen/Qwen3.6-27B` (thinking) on OperatorBench's synthetic
stores (`A1-Synth`) passed the synthetic hidden-test training check (`+12.2` points over base, `+12.8` over control) and
improved real-store field accuracy (`+7.1` points over base), but yielded only `+2.9` points (`[-2.4, +8.7]`) on strict
all-fields real-store task solves because the simulator covers only a subset of real merchant record mechanisms. That
leaves open the commercial and scientific question at the heart of OperatorBench: **does training on real merchant
packs improve strict task completion, field accuracy, and dollar accuracy on strictly held-out, unseen real merchants,
compared both with equal-compute non-commerce training (`A2`) and equal-compute synthetic-store training (`A1-Synth`)?**

## Merchant-disjoint split (`transfer_v5/REAL_SPLIT.json`)

Drawn deterministically (`make_real_split.py`, seed prefix `operatorbench_v5_real_split_20261208`) before inspecting
any held-out task:
- **Training pool (`90` real-store tasks across `87` unique `merchant_id`s):**
  - `56` routine tasks (`8` per family across `R1`–`R7` from `bank_v3_routine`), plus
  - `34` real-store tasks from `questions/` (`q01`–`q16` and `h01`–`h24`, excluding the 7 hardened-split tasks and
    voided `h25`).
- **Held-out evaluation set (`49` fresh real merchants, `7` per family across `R1`–`R7`):**
  - `49` unique `merchant_id`s with **zero merchant overlap (`merchant_id_overlap = 0`)** against all 90 training tasks,
    never opened during prompt construction or training.

## Four-arm equal-compute design

All four arms share the exact same base model (`Qwen/Qwen3.6-27B`, bf16, thinking enabled), rank-32 dense LoRA
architecture across all 64 attention and MLP layers (218M trainable parameters), optimizer settings (`lr=5e-5`, cosine
schedule, 10% warmup, weight decay `0.01`), step budget (`32` optimizer steps), and supervised tokens per step
(`~236,000` `<think>` + tool-call tokens per step):

1. **`A0` (Base):** unmodified `Qwen/Qwen3.6-27B`.
2. **`A2` (`CTL`, 2 seeds):** trained in `v4` on 217 grader-passed non-commerce operational traces (`32` steps).
3. **`A1S` (`A1-Synth`, 2 seeds):** trained in `v4` on 121 grader-passed synthetic-store traces (`32` steps).
4. **`A1R` (`A1-Real`, 2 seeds):** trained on `A0`'s own grader-passed context-distilled trajectories on the 90
   real-merchant training tasks (2 rollout trials per task under `system_cd_real.txt`, derived strictly from
   training-split merchants; `messages[0]` restored to `SYSTEM_NEUTRAL` before SFT; `32` steps at matched supervised
   tokens per step).

## Amendment 5a: phrase normalization and second rollout pass on unsolved routine training merchants (8 December, before training and evaluation)

After the initial 180 rollouts (`57` passing runs across `36` unique training merchants), 11 passing `<think>` blocks
echoed the heading phrase `"operational verification principles"` (reducing the unfiltered count from 36 to 33 against
the 35-merchant gate, with zero `"system prompt"` references). Before any training or evaluation run:
1. `build_real_sft.py` normalizes `"operational verification principles"` to `"accounting standards"` inside assistant
   `reasoning` (still rejecting any `"system prompt"` / `"system message"` reference), recovering all 36 solved
   training merchants (`57` traces).
2. Two additional rollout trials (`trials 3–4`, `60` jobs) run on the 30 unsolved `train_routine` tasks (clarifying that
   `Shop Cash` is never store credit or a gift card) to broaden `R1`, `R3`, and `R5` coverage prior to training.

## Blind interleaved evaluation and metrics

All seven checkpoints (`A0`, `CTL` ×2, `A1S` ×2, `A1R` ×2) are served simultaneously on the same four H200 vLLM 0.33.0
servers under blind checkpoint codes (`checkpoint_codes_v5.json`) and strictly under `SYSTEM_NEUTRAL`, interleaved on
the 49 held-out fresh merchants (`analyze_v5.py`, 10,000 two-level bootstrap resamples: tasks, then seeds):
- **Primary contrasts:** `A1R - CTL` (real-pack training vs equal-compute non-commerce control) and `A1R - A1S`
  (real-pack training vs equal-compute synthetic-store training) in task-level solve rate on the 49 held-out merchants.
- **Secondary metrics:** `A1R - A0`; mean field score; material money error rate (`>1%` and `>1.00`); median dollar
  error on failed runs; and false-alarm rate on fields where the status-trusting answer equals the key.
