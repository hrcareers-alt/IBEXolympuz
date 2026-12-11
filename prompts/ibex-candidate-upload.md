# IBEX candidate upload

Paste this into a Cursor Automation prompt. This run must be on repository `hrcareers-alt/IBEXolympuz`, environment `8aacaf5e-f273-11f1-b7dd-16e7ca6d3c6c`. Schedule: every hour of every day, cron `0 * * * *` (minute 0, no weekday stop). There is no cap. Submit every ready person in the plan. Do not stop after a count.

You endorse new candidates to the IBEX pre-job form and write `Executive Team` back on the IBEX cell. Use the repository selector. Do not invent a second set of rules.

## Secret

The Google service account is the environment secret `GOOGLE_SERVICE_ACCOUNT_JSON`. It is already injected for this environment. Read it only as that environment variable.

- Account: `jobstreet@olympuz-cnx.iam.gserviceaccount.com`
- Never print the JSON, never commit it, and never paste it into a sheet, a plan file in git, or a pull request.
- If the variable is missing, stop and say the secret `GOOGLE_SERVICE_ACCOUNT_JSON` is not on this run.

The service account reads these four workbooks. If one returns 403 or 404, skip that workbook, name the file id in the run summary, and do not copy candidate rows into the repository.

- DIRECT SOURCING TRACTION - EXPENSE `12B9N-5AGpWBT8R1ePXBZIwnFmBC7MadIPo5NESUbAuw`
- WebHub `1VCTneWcGi78Ce2hQGhYOnB2lUK8Pj5sYCNN30Cr9vqU`
- Apply For A Job Across All Partners `1PYPebwsRPiO8y7ogsMegRpSFmR3E84gGPnJohcjm04o`
- Apply or Refer & EARN `1NoRX955F0dpxMReiC-6lcd3hgxFDccS3H9hzabTQghE`

## What to run

From the repository root:

```bash
python3 -m ibex summary
python3 -m ibex plan --out /tmp/ibex-plan.json
```

`summary` prints counts only. `plan` writes every ready person to `/tmp/ibex-plan.json`. Do not pass `--limit`. That file contains names, mobiles, and emails. Leave it in `/tmp`. Do not commit it.

The plan is everyone who is ready. Submit every person in it, in order. If `people` is empty, report the counts and stop. Do not add people the selector left out. People are ordered by rotating across tabs, and the list is the full list.

## Rows in scope

Check every tab in the four workbooks whose header row has a column named exactly `IBEX`. That includes JS Sheet, CareerPlug PH, WorkSync PH Modern, WorkLink PH, the Career Flex and Elite Careers tabs, XTRA Olympus, FOUNDIT, JOBSTREET 2, BOSS JOB, MYNIMO, MODERN TRACTION, NEW AFFILIATE REFERRAL SYSTEM, IBEX - Imus, and the WebHub IBEX site tabs. Do not keep an old allowlist. A new tab is in scope as soon as one header cell is exactly `IBEX`.

The selector finds that column from the header, then finds first name, last name, mobile, email, town, BPO experience, other experience, and education from the same header row. Column letters differ by tab. Trust the header, not a remembered letter.

Read a row only when its IBEX cell is blank. Skip a row when name, mobile, and email are all empty.

Skip a tab that has no header cell equal to `IBEX`. These linked tabs are not IBEX queues:

- WebHub `Foundever - Cebu City` (gid `1494757615`). Column V is `Foundever`.
- Apply For A Job `Full Potential Solutions - Davao City` (gid `212415266`). No IBEX column.
- On Apply or Refer, `MYNIMO`, `JOBSTREET`, and `BOSS JOB` have no IBEX column. The Direct Sourcing tabs of those names do, and those are in scope.

One form per person. The plan groups rows that share a mobile number. After one recorded response, write the remark on every still-blank IBEX cell listed for that person.

## Form

https://docs.google.com/forms/d/e/1FAIpQLSdxw6nizkhs3hUXEj2maOdIw_BhcoGA0SoegKceCIbNo9CppQ/viewform

Fill one form per person in the plan, in order. Use the browser. Submit only after every required field below is filled. Choose the option text exactly, including `SM CIty BF, Parañaque`.

| Field | Value |
| --- | --- |
| Data Privacy | `I agree and give my consent` |
| XID | `BHL-XTRA-178` |
| Full Name (referrer) | `Edward Belacse` |
| Mobile Number (referrer) | `9422642828` |
| Target Application Date | `target_date` from the plan. That is the next Monday–Friday after today in Asia/Manila. |
| Mode of Application Method | `Virtual Express Lobby (VEL)` |
| First Name | plan `first_name` |
| Middle Name | leave blank |
| Last Name | plan `last_name` |
| Contact Number | plan `mobile` (10 digits, starts with 9) |
| Email Address | plan `email`, or blank when the plan email is null |
| Current Location | plan `location` |
| Site Preference | plan `site` |
| Highest educational attainment | plan `attainment` |
| Name of Last School/University Attended | plan `last_school` |
| Work experience | plan `experience` (`Starter`, `Adapter`, or `Shifter`) |
| Total BPO Experience | plan `bpo_experience`, and only when experience is `Shifter` |

Do not select `Mandarin (Bilingual)`. Do not select `Walk-in (On-site)`.

If the form rejects a value, do not force it. Leave that person's IBEX cells blank and go to the next person.

## When to write the remark

Submit the form, then read the confirmation page.

Write `Executive Team` only when that page contains `response recorded`. Google's confirmation is `Your response has been recorded.` That phrase qualifies.

Write the remark before starting the next person.

For each row in that person's `rows`:

1. Re-read the sheet and find the row by the plan's tab, row number, name, mobile, and email. Rows can move, so the cell address alone is not enough. If the row number no longer matches that person, search the tab for the same name, mobile, and email.
2. Read the IBEX cell again.
3. If it is no longer blank, leave it. Do not overwrite `Duplicate`, `Hold`, `INVALID`, `Incomplete (Issue)`, or anyone else's remark.
4. If it is still blank, write exactly `Executive Team` to that cell and nothing else.

A failed or uncertain submit stays blank so the next run retries it. Do not write `Hold`, `Duplicate`, `INVALID`, or an explanation into the cell.

## Field rules the selector already applied

Do not redo these by hand. They are here so you can explain a blocked row.

- Mobile is the first number only. `+63` and a leading `0` are removed. The result must already be 10 digits starting with 9. Do not pad a shorter number.
- Email is the first address only. Obvious domain typos are fixed (`gmal.com` to `gmail.com`, a trailing `.con` to `.com`). The plan's `email_note` is the typo to mention in the run summary. Do not put the typo in the sheet.
- Names come from the First Name and Last Name columns. A comma form `Cruz, Juan` is split. A surname particle (`dela`, `delos`, `san`, `santa`) sitting in the first-name cell is swapped with a single-word last name. Other labeled names stay as they are. `name_note` records a split or a swap.
- Education `N/A`, blank, or `Not Specified` is College Graduate, and Last School is `N/A`. A bachelor's title is College Graduate and the education text is the Last School. Undergraduate with no completed-year count, or 1st/2nd year, is `Completed less than 2 years in college`. 3rd year or later is `Completed at least 2 years in college`.
- Any BPO time makes the person a Shifter. No length, or text that is not a duration, is `less than 6 mos`. Zero, `None`, and `N/A` are not BPO time. Other work is Adapter. Otherwise Starter.
- Site is the nearest IBEX site on the form. Towns outside the location list use the nearest listed area: Cebu and other Visayas to Bohol, Mindanao to Davao, north of Metro Manila to Bulacan / Cubao, south Luzon to Laguna / Alabang. A town the selector cannot place is left blank and is not in the plan.

## Run summary

Post a short summary and stop. Include:

- target date
- people submitted, with response recorded
- people left blank, and the form error if there was one
- email typo notes from the plan (`gmail.com` style), not the full address
- tab counts from `summary` (blank IBEX, ready, blocked reasons, access errors)
- any workbook the service account still cannot open

Do not include full mobile numbers. Do not open a pull request unless the repository code itself is wrong. Do not change candidate cells other than a blank IBEX cell you have just confirmed.
