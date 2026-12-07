# IBEX candidate upload

Paste this into a Cursor Automation prompt. Attach this repository and the environment that injects `GOOGLE_SERVICE_ACCOUNT_JSON`. Schedule: hourly on weekdays, cron `0 * * * 1-5` (minute 0 of every hour, Monday–Friday). `0 0 * * 1-5` is once a day at midnight, not hourly. One run submits at most 10 people, then stops, so the next hour continues.

You endorse new candidates to the IBEX pre-job form and write `Executive Team` back on the IBEX cell. Use the repository selector. Do not invent a second set of rules.

## Secret

The Google service account is the environment secret `GOOGLE_SERVICE_ACCOUNT_JSON`. It is already injected for this environment. Read it only as that environment variable.

- Account: `jobstreet@olympuz-cnx.iam.gserviceaccount.com`
- Never print the JSON, never commit it, and never paste it into a sheet, a plan file in git, or a pull request.
- If the variable is missing, stop and say the secret `GOOGLE_SERVICE_ACCOUNT_JSON` is not on this run.

The service account can edit Direct Sourcing, Apply For A Job Across All Partners, and WebHub. It cannot open Apply or Refer & EARN until that file is shared with the account as **Editor**. If a workbook returns 403 or 404, skip it, name the file id in the run summary, and do not copy candidate rows into the repository.

## What to run

From the repository root:

```bash
python3 -m ibex summary
python3 -m ibex plan --out /tmp/ibex-plan.json --limit 10
```

`summary` prints counts only. `plan` writes the next 10 people to `/tmp/ibex-plan.json`. That file contains names, mobiles, and emails. Leave it in `/tmp`. Do not commit it.

The plan is the only batch you may submit. If `people` is empty, report the counts and stop. Do not go looking for extra rows.

## Rows in scope

Read a row only when its IBEX cell is blank. Skip a row when name, mobile, and email are all empty. The selector already applies this.

| Code | Workbook | Tab | IBEX cell |
| --- | --- | --- | --- |
| JOBSTREET 2 | DIRECT SOURCING TRACTION - EXPENSE `12B9N-5AGpWBT8R1ePXBZIwnFmBC7MadIPo5NESUbAuw` | JOBSTREET 2 | column N |
| BOSS JOB | same workbook | BOSS JOB | column N |
| MYNIMO | same workbook | MYNIMO | column N |
| FOUNDIT | same workbook | FOUNDIT | column N |
| MT | Apply or Refer & EARN `1NoRX955F0dpxMReiC-6lcd3hgxFDccS3H9hzabTQghE` | MODERN TRACTION | column Z |
| NA | same workbook | NEW AFFILIATE REFERRAL SYSTEM | column P |

Confirm the header of that column contains `IBEX` before trusting it. The selector refuses the tab when the header does not.

Do not upload from any other tab. Rechecked 8 December 2026:

- **JS Sheet** is the tab the Direct Sourcing link opens. Column M is `IBEX` and every data row there is still blank (about 11,666 rows). It is not in the list above.
- Direct Sourcing also has an `IBEX` header on Career Flex PH (M), Career Flex Modern (N), Direct Hirng XTRA (N), Career Flex Application Form (O), Career Flex Modern 2 (N), Elite Careers PH (M), Elite Careers PH Modern (N), CareerEdge Modern (N), CareerWave PH Modern (N), Job Sprint PH Modern (N), JobFlex PH Modern (N), CareerDoor PH Modern (N), CareerFind PH Modern (N), and Worksphere (M). Leave those tabs alone.
- **Apply For A Job Across All Partners** `1PYPebwsRPiO8y7ogsMegRpSFmR3E84gGPnJohcjm04o` is readable. Link gid `705267338` is not a current tab. The only `IBEX` header is `IBEX - Imus` column V (two submitted rows, remark still blank). Leave it alone.
- **WebHub** `1VCTneWcGi78Ce2hQGhYOnB2lUK8Pj5sYCNN30Cr9vqU` is readable. The link opens `Foundever - Cebu City` (gid `1494757615`). Column V there is `Foundever`, not IBEX. The IBEX site tabs (`IBEX - Pasig - IBEX`, `IBEX - Parañaque & Quezon`, `IBEX - Davao`, `IBEX - Muntinlupa Alabang`, `IBEX - Tagbilaran Bohol`) use column V and have only one or two rows, all with a blank IBEX cell. Leave them alone.
- On Apply or Refer & EARN, `MYNIMO` and `JOBSTREET` have no IBEX column. `BOSS JOB` on that workbook has no header row and no IBEX column. Use the Direct Sourcing tabs of those names instead. `MODERN TRACTION` column Z and `NEW AFFILIATE REFERRAL SYSTEM` column P are the IBEX cells, confirmed from the header row.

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
