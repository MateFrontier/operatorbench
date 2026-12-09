# Transfer pilot v6: expanded real-merchant tasks + frontier teacher + SFT + DPO, 2-fold out-of-merchant evaluation

Registered 8 December 2026, before any v6 rollout, training run, or evaluation run (`transfer_v6/REGISTRATION.sha256`).

## Design summary

1. **Merchant-disjoint 2-fold out-of-merchant structure (`REAL_SPLIT.json`, `merchant_id` overlap = 0):**
   - `Fold A` (`56` routine merchants, 8 per family `R1`–`R7`), `Fold B` (`49` routine merchants, 7 per family), and
     `Extra` (`34` store-ops merchants in `questions/`, excluding `hard7` and `h25`; 0 merchant overlap with Routine).
   - **Fold 1 real-merchant model (`A1R_F1`)** trains ONLY on `Fold A` + `Extra` (`90` merchants) and is evaluated ONLY
     on `Fold B` (`49` unseen merchants).
   - **Fold 2 real-merchant model (`A1R_F2`)** trains ONLY on `Fold B` + `Extra` (`83` merchants) and is evaluated ONLY
     on `Fold A` (`56` unseen merchants).
   - Together, out-of-merchant evaluation covers **all 105 frozen Routine merchants**, with zero merchant leakage.

2. **Multi-family task expansion + dual-model consensus verification (`expand_real_tasks.py`):**
   - Up to three additional `PREREG.md` + Amendment 3 families (`R1, R2, R3, R6, R7`) are instantiated per Routine
     merchant within that merchant's own fold.
   - An expanded task enters training **only** when `Qwen/Qwen3.5-397B-A17B-FP8` and `Qwen/Qwen3.6-27B` independently
     agree on every field within `grade.py` tolerances (`$0.01` on money, exact on integers).

3. **Symmetric SFT + On-Task DPO post-training (`train_sft_dpo_27b.py`, `rank=64, alpha=128`, 435M params):**
   - Both `A1-Real` and `CTL` (`A2`, non-commerce `bank_control`) receive `Qwen/Qwen3.5-397B-A17B-FP8` + `Qwen/Qwen3.6-27B`
     verified passing `<think>` trajectories (with `messages[0]` set to `SYSTEM_NEUTRAL`), train for identical Stage-1
     SFT steps (`36` steps, matched supervised tokens per step), and run identical Stage-2 length-normalized DPO + NLL
     (`16` steps, `beta=2.5`, `nll_weight=0.25`) pairing verified passing traces against base `Qwen/Qwen3.6-27B`'s own
     failing `SYSTEM_NEUTRAL` traces on the exact same tasks.

4. **Blind interleaved evaluation (`analyze_v6.py`):**
   - All checkpoints (`A0` base, `CTL-v6`, `A1-Synth`, `A1R_F1` on Fold B, `A1R_F2` on Fold A) run under blind codes
     and strictly under `SYSTEM_NEUTRAL`, evaluated with 10,000-resample paired bootstrap intervals.
