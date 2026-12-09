# Contributing

Thank you for checking our work. Key disputes are the most useful thing you can send us.

## Report a key error

Use the [key dispute](https://github.com/MateFrontier/sellerbench/issues/new?template=key_dispute.yml) template
for a dev or preview task. Tell us:

- the task id and the field you dispute;
- the key's value and the value you think is right;
- how you read the question, in a sentence or two;
- the records that decide it: order names, row ids, or a short script.

We re-derive the field from the records and from the generator's account of what happened in the store. Then we
answer on the issue with one of three outcomes:

- **The key is right.** We point to the records that decide it.
- **The key is wrong.** For a dev task, we fix the generator, which computes every dev key, and ship the corrected
  key and solution note in a new release. The CHANGELOG names the task, the field and the reason. For a preview task,
  the CHANGELOG also says how the fix moves the paper's synthetic numbers.
- **The question allows two readings.** We reword the question, or accept both answers (`also_accept` in the key),
  or drop the task. The CHANGELOG says which.

Hidden test and real-store tasks are never published, so their keys cannot be disputed in public. If a score on a
hidden split looks wrong, contact us through https://labs.usemate.ai/contact.

## Ask about a task, or report a bug

Use the task question template when a question or the data dictionary is unclear. Use the bug template for problems
with the harness, grader, generator, checks or docs.

## Change the code

1. Fork the repository and make a branch.
2. Run `python -m pytest -q` and `python scripts/release_checks.py checksums` before you open a pull request.
3. Keep the generator's output byte for byte the same, unless your change is meant to change the data. If it is, say
   so in the pull request: it needs a new release and rebuilt checksums.
4. Never commit API keys, run transcripts with secrets in them, or anything from a hidden split.

Maintainers rebuild `SHA256SUMS` when they cut a release, so a pull request that changes a released file fails the
checksum test until then. Say in the pull request that you expect it.

## Versions

Releases follow [semantic versioning](https://semver.org). For a benchmark, the question is whether old scores still
compare with new ones.

- **MAJOR**: scores stop being comparable. Tasks join or leave a scored split, a hidden test task is voided, the
  grading rules change, or the harness changes what the agent sees (prompt, tools or limits).
- **MINOR**: additions that leave existing scores comparable, and corrected dev keys. New splits, new task families in
  a new split, new harness providers. Each corrected dev key is listed with its reason.
- **PATCH**: fixes that change no question, record, key or score. Docs, tests, CI, and code that leaves every output
  the same.

Hidden test keys never change after their commitment in `commitments/` is published. If one is wrong, we void that
task for every model and say so in a MAJOR release.

## Cut a release (maintainers)

1. Update `version` in `CITATION.cff` and the top of `CHANGELOG.md`, with the date.
2. Build the release folder from the question bank, which runs every check and rewrites `SHA256SUMS`.
3. Run `python -m pytest -q` in the release folder.
4. Tag `vMAJOR.MINOR.PATCH` and publish a GitHub release whose notes give the SHA-256 of `SHA256SUMS`.
