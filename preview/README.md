# The preview benchmark

Before V1, we shared a preview of SellerBench privately with AI lab teams for review. This folder holds its
synthetic benchmark: 150 tasks on 16 synthetic stores, with every question, every store's records and every answer
key. The keys are public, so anyone can rescore the paper's synthetic numbers.

The stores are generated. They come from an earlier version of the store simulator, so `generator/` does not rebuild
them; `SHA256SUMS` lists a checksum for every file here. The preview has no solution notes and no task meta.

## What the paper uses

The paper's synthetic reference is the preview. Its Figure 1 and its matched table use the 96 preview tasks in the six
families that the real-store splits share:

- `monthly_close`
- `sales_tax`
- `ship_speed`
- `new_vs_returning`
- `refunds_scorecard`
- `welcome_codes`

`preview/tasks.json` marks those tasks with `"matched": true`. The other 54 tasks (`sale_review`, `card_approvals`,
`support_a` and `support_b`) are released too, but the paper's comparison leaves them out.

## Layout

```
tasks.json                                every preview task: id, store, track, family, answer fields, matched
stores/<store>.zip                        a store's records: CSV tables and a README.md data dictionary
tasks/<task>/question.md                  the question, as the paper's runs got it
tasks/<task>/prompt_for_chat_apps.md      the same question, with instructions for chat apps
tasks/<task>/task.json                    the task's store zip and answer fields
tasks/<task>/key/answer_key.json          the answer key
```

## Grade and rescore

Grade one answer:

```
python harness/grade.py preview/tasks/s001_monthly_close/key/answer_key.json answer.json
```

Run a model on preview tasks in the paper's harness (same prompt, tools and limits as the dev split):

```
python harness/run.py --model claude-opus-5-5 --bank preview/tasks --questions s001_monthly_close --trial 1
```

Each run's grade lands in `runs/<model>/<task>/trial1/grade.json`. To rescore the paper's synthetic side, run every
task with `"matched": true` once per model and count the tasks whose grade says `"passed": true`. A task is solved
only if every field is right.
