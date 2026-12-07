# Agents

This repository prepares IBEX endorsements. The default command is a dry-run.

- Run `python3 -m ibex summary` to show counts.
- Do not submit https://docs.google.com/forms/d/e/1FAIpQLSdxw6nizkhs3hUXEj2maOdIw_BhcoGA0SoegKceCIbNo9CppQ/viewform unless the user, or the automation prompt in `prompts/ibex-candidate-upload.md`, tells you to upload the current batch.
- Do not write sheet cells unless that same prompt tells you to write `Executive Team` after the form shows `response recorded`.
- `GOOGLE_SERVICE_ACCOUNT_JSON` is an environment secret. Never print it, commit it, or copy it into the chat.
- `python3 -m ibex plan` writes contact details. Keep that file in `/tmp` and do not commit it.
