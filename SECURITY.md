# Security

## Report privately

Tell us privately, not in a public issue, if you find any of these in this repository, its history or its releases:

- an API key, token, password or other credential;
- material from a hidden split: a test question, store record, key or seed, a commitment salt, or anything from a
  real-store task;
- real personal data, or the real name or data of a store, brand or customer;
- details of our internal systems, such as cloud project names or internal file paths.

Report it through GitHub's private vulnerability reporting (the repository's **Security** tab, then **Report a
vulnerability**), or through https://labs.usemate.ai/contact. Say where you found it: the file, the line or the
commit. Do not copy the secret or the data into your report.

Please do not use what you found, share it, or test it against our services.

## What we do

1. We confirm the report and reply to you.
2. We revoke or rotate any credential.
3. We remove the material, from history if needed, and publish a fixed release. The CHANGELOG records the fix
   without repeating what leaked.
4. If a hidden key or seed leaked, we retire the affected tasks and say so.

## Not a security issue

Dev keys and solution notes, and the preview's keys, are public by design. So are the generator and the dev seeds:
anyone can rebuild the dev split. Please report wrong keys with the
[key dispute](https://github.com/MateFrontier/sellerbench/issues/new?template=key_dispute.yml) template instead.

The harness runs code that a model writes. Run it inside the sandbox (macOS) or inside a container or VM with no
network. A run outside them is not a vulnerability in this repository.
