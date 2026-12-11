# IBEX upload

This repo selects candidates for the IBEX pre-job form and holds the prompt a Cursor Automation should follow.

The selector only reads sheets. It does not submit the form and it does not write remarks.

## Secret

Cloud Agents and automations on this environment receive:

`GOOGLE_SERVICE_ACCOUNT_JSON`

That value is a Google service-account key for `jobstreet@olympuz-cnx.iam.gserviceaccount.com`. It is injected by the environment. Do not commit a key file.

Share every traction workbook with that account as **Editor** or the run cannot read or write it.

The selector checks every tab in these workbooks whose header row has a column named `IBEX`. Tabs without that header are skipped.

- DIRECT SOURCING TRACTION - EXPENSE, `12B9N-5AGpWBT8R1ePXBZIwnFmBC7MadIPo5NESUbAuw`
- WebHub, `1VCTneWcGi78Ce2hQGhYOnB2lUK8Pj5sYCNN30Cr9vqU`
- Apply For A Job Across All Partners, `1PYPebwsRPiO8y7ogsMegRpSFmR3E84gGPnJohcjm04o`
- Apply or Refer & EARN, `1NoRX955F0dpxMReiC-6lcd3hgxFDccS3H9hzabTQghE`

## Run the dry-run

```bash
python3 -m pip install -r requirements.txt
python3 -m ibex summary
```

`summary` prints counts for blank IBEX cells, rows ready to endorse, and rows left blank (mobile, location, education). It does not print candidate names or numbers.

```bash
python3 -m ibex plan --out /tmp/ibex-plan.json
```

The plan file is every ready person. It contains contact details, so it stays in `/tmp`. There is no batch cap.

```bash
python3 -m unittest tests.test_mapping tests.test_headers
```

## Automation prompt

The paste-ready prompt is [prompts/ibex-candidate-upload.md](prompts/ibex-candidate-upload.md).

Create the automation at [cursor.com/automations](https://cursor.com/automations), attach this repository and this environment, and paste that prompt. Set the trigger to cron `0 * * * *`: every hour of every day, including weekends. Each run submits every ready person. There is no batch cap. It writes `Executive Team` only after the form page says the response was recorded.
