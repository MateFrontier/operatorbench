# Filming SellerBench V1

A five-minute segment that shows whether a model can be trusted with a store's numbers.

## The setup (2 minutes)

1. Pick a dev task from `tasks.json`. Each one is a single store and a single question.
2. Open a new chat with code execution on (ChatGPT, Claude, Gemini or Grok). Use a temporary chat with memory off.
3. Upload the store's zip from `dev/stores/` (the task's `task.json` names it) and paste
   `dev/tasks/<task>/prompt_for_chat_apps.md`.
4. Let the model work. Most runs take one to five minutes.

## The reveal (1 minute)

Save the model's JSON as `answer.json` and grade it:

```
python harness/grade.py dev/tasks/<task>/key/answer_key.json answer.json
```

The grader marks each field right or wrong. A task counts only if every field is right, the way a finance lead would
sign it.

## Why it's wrong (2 minutes)

Open the task's `SOLUTION.md`. It lists each field's right value, the record mechanisms that change it (an order marked
paid where the only "payment" is a staff member clearing a free replacement, a parcel marked fulfilled that no carrier
ever scanned, a refund record whose money never reached the customer) and orders in the store that carry each one.
Find one of those orders in the store's CSV files and show the record on screen.

Use dev tasks: their keys and notes are public. Hidden test and real-store tasks are never published.

## Sharing results

Tell us the model, the app or API, the settings, the date and the kit version. We add community runs to the
leaderboard as dev-split results, with a link to your video. Contact: https://labs.usemate.ai/contact
