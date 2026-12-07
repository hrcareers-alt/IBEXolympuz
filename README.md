# IBEX upload

This repo selects candidates for the IBEX pre-job form and holds the prompt a Cursor Automation should follow.

The selector only reads sheets. It does not submit the form and it does not write remarks.

## Secret

Cloud Agents and automations on this environment receive:

`GOOGLE_SERVICE_ACCOUNT_JSON`

That value is a Google service-account key for `jobstreet@olympuz-cnx.iam.gserviceaccount.com`. It is injected by the environment. Do not commit a key file.

Share every traction workbook with that account as **Editor** or the run cannot read or write it. Direct Sourcing is already shared. These still need sharing:

- Apply or Refer & EARN, `1NoRX955F0dpxMReiC-6lcd3hgxFDccS3H9hzabTQghE` (MODERN TRACTION and NEW AFFILIATE)
- `1VCTneWcGi78Ce2hQGhYOnB2lUK8Pj5sYCNN30Cr9vqU`
- Apply For A Job Across All Partners, `1PYPebwsRPiO8y7ogsMegRpSFmR3E84gGPnJohcjm04o` (not uploaded; none of its tabs are in the named list)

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

Create the automation at [cursor.com/automations](https://cursor.com/automations), attach this repository and this environment, paste that prompt, and schedule it on weekdays. Each run submits at most 10 people, and only after the form page says the response was recorded does it write `Executive Team`.
