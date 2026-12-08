# Transfer pilot v4: registration (amendment 4 to TRANSFER_TEST_PROTOCOL.md)

Registered 7 December 2026, before any v4 training-set rollout, training run, or evaluation run. Its SHA-256 and the
hashes of every code and prompt file it names are recorded in `transfer_v4/REGISTRATION.sha256`.

## Why v4 follows v2 and v3

- **v2** (`Qwen/Qwen3.6-35B-A3B`, non-thinking, unhinted rejection sampling) passed the infrastructure checks (0 of
  1,499 runs failed for infrastructure), but failed the protocol's synthetic training check: with 3B active parameters
  per token, thinking disabled, and all 256 routed MoE experts frozen under LoRA, the base model solved only 24 of 462
  shared-family training tasks, giving A1 almost no training signal in the families that mirror real stores. Its
  secondary teacher arm (`A1T`, GPT-6.2 Astra action-only traces without hidden reasoning) collapsed because training
  without reasoning taught the student to emit complex scripts with no chain of thought.
- **v3** (`Qwen/Qwen3.6-35B-A3B`, non-thinking, task-specific hints in the user prompt) stopped at its pre-registered
  Gate 1b before any training or evaluation: in non-thinking mode the student wrote its reasoning as Python comments
  quoting the user-prompt hints (`# According to the audit note...`), leaving only 4 usable traces out of 462 tasks.

A 35-task development headroom check on dense `Qwen/Qwen3.6-27B` with thinking enabled (`enable_thinking=true`,
`preserve_thinking=true`) solved both structural problems:
1. Under `SYSTEM_NEUTRAL`, `Qwen/Qwen3.6-27B` finished 35 of 35 runs within the 70-call budget (0 tool-call-limit
   failures), solving 2 of 35 tasks (5.7%, mean field score 32.6%) — missing almost exclusively on status-trusting
   record mechanisms.
2. Under on-policy context distillation (`system_cd_a1.txt`, general verification rules derived strictly from
   `storesim21` with no real-store input and no task-specific spoilers), `Qwen/Qwen3.6-27B` solved 11 of the same 35
   tasks (31.4%) with natural first-person `<think>` reasoning and zero references to system instructions.

## Design

| Part | Choice |
|---|---|
| Student (`A0`) | `Qwen/Qwen3.6-27B` (dense 27.8B, bf16), thinking enabled (`enable_thinking=true`, `preserve_thinking=true`) |
| `A1` | `A0` + dense LoRA trained by on-policy context-distilled rejection sampling on `bank_transfer_train` (7 shared families) |
| `A2` (`CTL`) | `A0` + dense LoRA trained by the identical on-policy context-distilled rejection sampling procedure on `bank_control` (6 non-commerce families), matched on optimizer steps and supervised tokens per step |
| Seeds | 2 per trained arm (seeds 1 and 2) |
| Training check | Synthetic hidden test (`MATCHED90`, 90 frozen tasks, root `5c0d121b…`), 1 run per task per checkpoint |
| Primary test | Real stores, routine split (105 frozen tasks, root `6d8dcc11…`), 2 runs per task per arm (`A0` ×2 trials, `A1` seeds 1 & 2 ×1 trial each, `CTL` seeds 1 & 2 ×1 trial each = 210 runs per arm) |
| Primary result | `A1 - A2` in task-level solve rate on the routine split |

## Training procedure (symmetric across A1 and A2)

1. **Rollouts.** `A0` runs 350 synthetic-store tasks (`d2001`–`d2050` across the 7 shared families: `monthly_close`,
   `new_vs_returning`, `refunds_scorecard`, `sale_review`, `sales_tax`, `ship_speed`, `welcome_codes`) with
   `transfer_v4/system_cd_a1.txt` (general verification rules derived solely from `storesim21`), and 240 non-commerce
   tasks (`c001`–`c040` across the 6 families of `gen_control.py --per-family 50 --seed 9001`: weather, library,
   exams, league, flights, issues) with `transfer_v4/system_cd_ctl.txt` (analogous operational verification rules).
2. **Context distillation & Gate 1** (`transfer_v4/build_cd_sft.py`). Keep runs that `grade.py` passes (one per task),
   replace `messages[0]["content"]` with `SYSTEM_NEUTRAL.format(max_calls=70)`, drop any trace that mentions system
   instructions or exceeds 131,072 tokens, and require at least 80 clean traces in each arm (Gate 1).
3. **Compute matching.** `A1` trains with `batch=8`, `epochs=2.0` (`steps = ceil(ceil(N_a1 / 8) * 2)`). `CTL` sets
   `batch = round(sup_per_step_a1 / mean_sup_ctl)` and `epochs` so `CTL` executes the exact same number of optimizer
   steps and the same supervised (`<think>` + tool-call) tokens per step as `A1`.
4. **Optimization** (`transfer_v4/train_lora_27b.py`). Dense LoRA (`rank=32`, `alpha=64`, `dropout=0`) on every layer's
   `self_attn.(q|k|v|o)_proj`, `linear_attn.(in_proj_qkv|in_proj_z|out_proj)`, and `mlp.(gate_proj|up_proj|down_proj)`.
   Loss on assistant tokens only (`preserve_thinking=true`). AdamW (`lr=5e-5`, `weight_decay=0.01`, cosine schedule,
   10% warmup, grad clip 1.0, bf16). Final checkpoint at the fixed step budget.

## Inference, blinding, and Gate 2

- vLLM 0.33.0, one server per H200, serving `A0` and all four adapters together under blind checkpoint codes
  (`checkpoint_codes_v4.json`).
- **Evaluation system prompt:** strictly `SYSTEM_NEUTRAL` (`TV2_SYSTEM_FILE` unset on every evaluation run).
- Thinking mode: `enable_thinking=true`, `preserve_thinking=true`, `temperature=0.6`, `top_p=0.95`, `top_k=20`,
  `min_p=0.0`, `presence_penalty=0.0` (the model card's coding/agentic thinking settings), max 24,576 tokens per turn,
  262,144-token context, max 70 tool calls, 20 concurrent runs per server.
- **Gate 2 (protocol training check):** all five checkpoints run the 90 synthetic hidden-test tasks first. If the 95%
  two-level bootstrap interval for `A1 - A0` in task-level solve rate does not lie above zero, the pilot stops and
  reports an inconclusive result without running the real-store split. If Gate 2 passes, all five checkpoints run the
  105 frozen routine tasks.

## Amendment 4a: two-pod execution and evaluation budget guard (7 December, during training, before any evaluation run)

Written while the four LoRA adapters were at optimizer step 4 of 32, before any checkpoint ran on any synthetic-test
or real-store evaluation task.

1. **Two-pod execution.** To halve wall-clock time at the same GPU-hour cost, a second identical 4× H200 pod
   (`mate-transfer-v4b`, same container image, `vllm==0.33.0`, `nvidia-cuda-nvcc==13.5.37`, `Qwen/Qwen3.6-27B`
   weights, and `--gpu-memory-utilization 0.94` with 14 concurrent runs per GPU so prefix cache hit rates stay above
   80%) ran the 240 `CTL` rollouts and the final 66 `A1` rollouts, and trains seed 2 (`a1_s2`, `ctl_s2`) in parallel
   with Pod 1 training seed 1 (`a1_s1`, `ctl_s1`). During evaluation, both pods serve `A0` and all four adapters with
   identical flags; tasks are sharded `0::2` (Pod 1) and `1::2` (Pod 2) so all five checkpoints for any given task
   always execute interleaved on the same physical pod. When `ctl_s1` and `ctl_s2` finish ahead of `a1_s1` and
   `a1_s2`, GPUs 2–3 on each pod begin serving `A0`, `ctl_s1`, and `ctl_s2` on their shard's `A0`/`CTL` jobs; GPUs
   0–1 join with all five checkpoints as soon as `a1_s1` and `a1_s2` finish.
2. **Evaluation sample sizes to fit prepaid balance.** Dense 27B training runs at ~4.5 minutes per step (`$89` across
   the four adapters), leaving ~$117 (`5.5` pod-hours) of prepaid credit. To ensure evaluation completes without
   exhausting the balance while keeping **100% of the 105 frozen routine tasks** on the primary contrast (`A1 - CTL`,
   210 runs vs 210 runs):
   - `A0` runs 1 trial (instead of 2) on each of the 105 routine tasks (saving 105 runs without affecting `A1 - CTL`);
   - Gate 2 (`MATCHED90`) uses a pre-registered family-stratified sample of 54 tasks (9 per family, drawn with
     `random.Random(20261207)` before evaluation) × 1 run per checkpoint (270 runs instead of 450).

## Amendment 4b: full 90-task synthetic test restored after balance top-up (7 December, before any real-store run)

During Gate 2 the RunPod prepaid balance was topped up (`$286.90`), removing the budget constraint that motivated the
54-task subset in Amendment 4a. Before any real-store routine task ran, the remaining 36 `MATCHED90` tasks (`0::2` on
Pod 1, `1::2` on Pod 2, all five checkpoints per task on the same pod) were restored so the training check covers all
90 tasks of the frozen `MATCHED90` split alongside all 105 tasks of the frozen routine split.

## Deviations from TRANSFER_TEST_PROTOCOL.md

1. Mate runs both training and evaluation in-house; separation is procedural (`system_cd_a1.txt` is written solely
   from `storesim21` code and development artifacts, never from real-store packs, keys, or catalogues).
2. 2 training seeds per trained arm and 2 routine runs per task per arm (`A0` ×2 trials, `A1` 2 seeds ×1 trial, `CTL`
   2 seeds ×1 trial), rather than 3 seeds × 5 runs.
3. Training uses on-policy context-distilled rejection sampling rather than multi-turn RL.
4. `A3`, the 7-task hardened split, and the no-pack probe are not run; the routine split is gated on the synthetic
   training check; container isolation is by unprivileged Linux user (`sbx`) rather than namespaces.
