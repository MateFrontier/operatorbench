# Transfer pilot v2: registration (amendment 1 to TRANSFER_TEST_PROTOCOL.md)

Registered 6 December 2026, before any v2 checkpoint ran on a real-store task. Mate ran this pilot in-house on
rented GPUs, playing both the lab's part and Mate's part of the protocol. This document fixes the design, the
inference settings, the metrics and the decision rule. Its SHA-256 is recorded in `transfer_v2/REGISTRATION.sha256`
before the evaluation jobs are written. Anything below that changes after the first real-store run is reported as a
deviation.

## Why a second pilot

The first pilot (Qwen2.5-7B-Instruct, the night of 5 December) did not measure transfer. Of the 124 graded runs of
its trained arm, 104 ended in server errors, not model answers: llama.cpp split a 131,072-token context across six
slots, so any run past 22,016 tokens was refused (HTTP 400), and malformed tool-call JSON came back as HTTP 500 and was
retried until the harness gave up. Those runs were scored as wrong. Its control arm trained on 40 short traces
against the trained arm's 87 long ones, so the arms were not compute-matched, and its loss covered the system prompt
and tool output as well as the model's own turns. Its results are withdrawn and not reported as a transfer result.

## Design

| Part | Choice |
|---|---|
| Base checkpoint (A0) | `Qwen/Qwen3.6-35B-A3B`, Hugging Face revision `345d467b117d1fd5eda9b879a5988de9ae5f47a7`, bf16 |
| A1 | A0 + LoRA trained on A0's own grader-passed runs on training-range synthetic stores |
| A2 (CTL) | A0 + LoRA trained by the identical procedure on a non-commerce control environment |
| A3 | Not run |
| Seeds | 2 per trained arm (training seeds 1 and 2) |
| Primary test | Real stores, routine split: the 105 frozen tasks (root `6d8dcc11…`), 2 runs per task per checkpoint |
| Training check | Synthetic stores, hidden test split: the frozen 90-task family-matched sample (root `5c0d121b…`), 1 run per task per checkpoint |
| Primary result | A1 − A2 in task-level solve rate on the routine split |

## Training (identical for A1 and A2)

Rejection-sampling fine-tuning: one round of expert iteration with the OperatorBench grader as the reward.

1. **Rollouts.** A0 runs every task in its arm's training environment once, in the evaluation harness with the
   evaluation inference settings below.
   - A1's environment: `bank_transfer_train`, 801 tasks on 66 simulator stores generated from training-range seeds
     (worlds d2001–d2066), in 13 families. No real-store record or task is in it.
   - A2's environment: `transfer_v2/ctl_env/gen_control.py --per-family 90 --seed 9001`, 540 tasks in six non-commerce
     families (weather stations, library loans, exam results, a football league, flight operations, an issue
     tracker). Same tool, file layout, answer format and grader. Nothing about orders, payments, refunds, shipping
     or tax.
2. **Filter.** Keep runs the grader passes; one run per task. Leave out runs longer than 65,536 tokens.
3. **Select** (`transfer_v2/train/build_sft.py`, seed 20261206). N = the smaller pool, capped at 400. A1 takes a
   family-stratified sample of N; A2 takes N traces chosen to match A1's supervised-token count within 2%. Both arms
   therefore train on the same number of traces for the same number of optimizer steps on (within 2%) the same
   number of supervised tokens. Total tokens processed differ, because commerce records are larger; both are
   reported.
4. **Train** (`transfer_v2/train/train_lora.py`). LoRA rank 32, alpha 64, no dropout, on the attention projections
   (full attention q/k/v/o, linear attention in_proj_qkv/in_proj_z/out_proj) and the shared-expert MLP of every
   language-model layer; routed experts, embeddings and head frozen. Loss on assistant tokens only (reasoning, text
   and tool calls), rendered with the model's chat template exactly as at inference. AdamW, learning rate 1e-4,
   cosine schedule, 5% warmup, 2 epochs, 8 traces per optimizer step, gradient clip 1.0, bf16.
5. **Checkpoint rule.** The final checkpoint at the fixed budget. No checkpoint is chosen using any evaluation result.

## Inference settings (every arm, every split)

- vLLM 0.33.0, one server per H200, base model plus the four adapters served together; A0 is the base model on the
  same LoRA-enabled server.
- Non-thinking mode (`enable_thinking: false`, `preserve_thinking: true`), temperature 0.7, top_p 0.8, top_k 20,
  min_p 0, presence_penalty 1.5: the model card's non-thinking settings. Chosen on 6 December from a pilot of A0 on 52
  training-range synthetic tasks, before any real-store run: on the 16 tasks both modes had finished, non-thinking
  passed 10 and thinking 7, with fewer tokens and less time.
- At most 24,576 generated tokens per turn; context 262,144 tokens (the model's native maximum). A run that outgrows
  the context ends as a model failure ("context limit"), like running out of tool calls.
- Harness: `transfer_v2/harness` (the Mate API harness's agent loop, prompt, tools and grader, with a Linux sandbox
  and a vLLM provider). Neutral system prompt, 70 tool calls, one submission.
- Arm identities are hidden behind checkpoint codes in the job files; grading is mechanical against the frozen keys.

## Metrics and decision rule

As TRANSFER_TEST_PROTOCOL.md sections 6 and 7, computed by `transfer_v2/analysis/analyze.py`:

- **Primary:** task-level solve rate on the routine split, pooling an arm's checkpoints; contrast A1 − A2.
- **Intervals:** 95%, two-level bootstrap, 10,000 resamples: tasks with replacement (paired across arms), then
  checkpoints within each arm.
- **Decision:** positive transfer if the interval lies above zero, negative if below, otherwise no detectable
  transfer, stating the largest gain the interval rules out.
- **Training check:** A1 − A0 on the synthetic test sample; it passes if the interval lies above zero. If it fails,
  the transfer result is reported as inconclusive, not negative.
- **Secondary:** A1 − A0 and A2 − A0 on the routine split; mean field score with the same bootstrap; material money
  error rate; false-alarm rate on fields whose status-trusting answer equals the key (harm check); reliability; stop
  reasons; tool calls.
- Tasks enter the paired comparison if every checkpoint has at least one graded run on them. A run that still fails
  for infrastructure after two reruns is reported, not scored.

## Amendment 1a: evaluation schedule (6 December, before any real-store run)

Rollouts ran slower than planned (the servers are compute-bound at about 13 seconds per agent turn), so evaluation
is pipelined with training. Each trained arm's two seeds train on their own GPUs. When the CTL adapters finish, GPUs 2
and 3 serve the base model (under A0's code) and the CTL adapters and run every A0 and CTL evaluation job. When the
A1 adapters finish, GPUs 0 and 1 serve the base model and all four adapters and run the A1 jobs; at the end, idle
servers take over remaining jobs. Every server runs the same vLLM build, model files and flags, A0 is always the base
model on a LoRA-enabled server, and no setting depends on any result. Arms are therefore not interleaved in time;
nothing in the harness depends on wall time except the three-hour run limit, which does not bind.

## Amendment 2: compute matching and a teacher-trace arm (6 December, before any real-store run)

Written after the rollouts and the training-set selection, and before any checkpoint ran on a real-store or
synthetic test task.

**What the rollouts showed.** A0 passed 349 of 1,341 rollouts. On A1's environment it passed 213 of 801 tasks, but
almost none in the families that share a business question with the real stores: 1 of 66 in monthly close, 1 of 66
in new versus returning, 0 of 66 in shipping speed, 1 of 66 in welcome codes, 4 of 66 in refunds, 10 of 66 in sales
tax and 7 of 66 in the sale review. 195 of A1's 213 traces come from families with no real-store counterpart
(processing fees, disputes, payouts, support and card approvals). Rejection sampling cannot supply a trace the base
model cannot produce, and the training check's 90 tasks all come from the six shared families, so the registered A1
is unlikely to pass the training check and leave the transfer question answerable.

**Change 1: CTL is compute-matched by optimizer steps and supervised tokens per step.** The registered rule (same
number of traces, supervised tokens within 2%) was infeasible: the 213 control traces carry 1.51M supervised tokens
against A1's 2.80M, and all 347 passing control traces carry 2.02M. `build_sft.py` did not enforce the bound. CTL now
trains on all 347 passing control traces, 18 per step, for the same 54 steps as A1 (2.7 epochs): about 105,000
supervised tokens per step for both arms, about 5.7M supervised tokens processed by each. Tokens processed, counting
records and tool output: CTL about 12.4M, A1 about 15.4M. Selection and plan: `transfer_v2/train/build_matched.py`.

**Change 2: a pre-specified secondary arm, A1T (teacher traces).** The same LoRA recipe trained on a frontier teacher's
grader-passed runs on the same training-range tasks: GPT-6.2 Astra (maximum reasoning effort) in the OperatorBench API
harness with the neutral prompt, run on 4 December 2026 (`runs_transfer_distill/gpt-6.2-astra`). It passed 431 of
467 runs; 386 fit the 65,536-token cap. The API never returned the teacher's reasoning, so the traces carry its visible
text, tool calls and tool results only (`transfer_v2/train/teacher_traces.py`), which suits the student's non-thinking
mode. 15 traces per step, 55 steps (2.08 epochs): 1.12M supervised tokens (about 2.3M processed) and 12.1M tokens
(about 25M processed). Seeds 1 and 2.

**Contrasts.** The primary result is unchanged: A1 − CTL on the routine split, gated by A1 − A0 on the synthetic test
sample. Pre-specified secondary results: A1T − CTL on the routine split, gated by A1T − A0 on the synthetic test
sample; and A1T − A0 and A1T − A1. A1T and CTL differ in the demonstrator (a frontier model against the student
itself) as well as the domain; no teacher traces exist for the control environment. A1T − A1 compares demonstrators
within OperatorBench's environment at the same number of optimizer steps.

**Schedule.** Amendment 1a's split schedule is not used. When all six adapters exist, every GPU serves the base model
and all six adapters, and one runner evaluates the seven checkpoints together, interleaved in a fixed shuffled order,
at 30 runs per server (generation at 56 runs per server overflowed the prefix cache).

## Deviations from TRANSFER_TEST_PROTOCOL.md

1. Mate trained the arms itself; there is no external lab, and the separation of training and evaluation teams is
   by procedure, not by people. No real-store pack, question or key enters any training set: training sets are built
   only from the two training environments above.
2. 2 seeds per trained arm and 2 runs per routine task per checkpoint (the protocol recommends 3 and 5). By the
   protocol's power table this detects roughly a 10 to 12 point difference, not 8.5.
3. Training is rejection-sampling fine-tuning, not RL; the reward is the grader's pass/fail.
4. A3 (the lab's best alternative) is not run. The hardened split and the no-pack probe are not run.
5. The time limit per run is 3 hours of wall time, not 60 minutes, because many runs share each server and wall time
   includes queueing; the 70-call limit binds first in practice.
6. The sandbox isolates by user, not by namespace: the model's code runs as an unprivileged user that cannot read
   the task banks, keys or harness. The pod offers no network isolation; proxy settings point at a dead port.
7. The string-overlap scan of section 9 is replaced by construction: A1's records come from the simulator at
   training-range seeds and A2's from the generator above.
