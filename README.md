# IBEX upload

This repo selects candidates for the IBEX pre-job form and holds the prompt a Cursor Automation should follow.

The selector only reads sheets. It does not submit the form and it does not write remarks.

## Secret

Cloud Agents and automations on this environment receive:

`GOOGLE_SERVICE_ACCOUNT_JSON`

That value is a Google service-account key for `jobstreet@olympuz-cnx.iam.gserviceaccount.com`. It is injected by the environment. Do not commit a key file.

Share every traction workbook with that account as **Editor** or the run cannot read or write it.

Readable by the service account as of 8 December 2026:

- DIRECT SOURCING TRACTION - EXPENSE, `12B9N-5AGpWBT8R1ePXBZIwnFmBC7MadIPo5NESUbAuw`. The link opens JS Sheet (IBEX column M, still blank). The upload uses JOBSTREET 2, BOSS JOB, MYNIMO, and FOUNDIT, column N.
- Apply For A Job Across All Partners, `1PYPebwsRPiO8y7ogsMegRpSFmR3E84gGPnJohcjm04o`. Link gid `705267338` is not a current tab. Only `IBEX - Imus` column V is an IBEX header, and it is not uploaded.
- WebHub, `1VCTneWcGi78Ce2hQGhYOnB2lUK8Pj5sYCNN30Cr9vqU`. The link opens Foundever - Cebu City, where column V is Foundever. Five IBEX site tabs use column V and are not uploaded.

Still not shared with the service account:

- Apply or Refer & EARN, `1NoRX955F0dpxMReiC-6lcd3hgxFDccS3H9hzabTQghE`. MODERN TRACTION column Z and NEW AFFILIATE column P are the IBEX cells. The connected Google account can read them; the service account cannot.

## Run the dry-run

```bash
python3 -m pip install -r requirements.txt
python3 -m ibex summary
```

`summary` prints counts for blank IBEX cells, rows ready to endorse, and rows left blank (mobile, location, education). It does not print candidate names or numbers.

```bash
python3 -m ibex plan --out /tmp/ibex-plan.json --limit 10
```

The plan file is the next batch for the automation. It contains contact details, so it stays in `/tmp`.

```bash
python3 -m unittest tests.test_mapping
```

## Automation prompt

The paste-ready prompt is [prompts/ibex-candidate-upload.md](prompts/ibex-candidate-upload.md).

Create the automation at [cursor.com/automations](https://cursor.com/automations), attach this repository and this environment, and paste that prompt. Set the trigger to cron `0 * * * 1-5`: every hour on the hour, Monday through Friday. `0 0 * * 1-5` runs once a day and is the wrong expression for this. Each run submits at most 10 people, and only after the form page says the response was recorded does it write `Executive Team`.
