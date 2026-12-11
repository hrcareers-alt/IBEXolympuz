"""Dry-run the IBEX candidate selector.

Prints counts only. `plan` writes every ready person, including contact details,
for the automation agent. This command never opens the form and never writes
a remark.
"""

from __future__ import annotations

import argparse
import json
import sys

from ibex.sheets import SheetsError, sheets_service
from ibex.select import select_candidates
from ibex.sources import SECRET_ENV, SERVICE_ACCOUNT_EMAIL


def _print_summary(selection) -> None:
    print(f"Target application date (next business day, Asia/Manila): {selection.target_date}")
    print(f"Service account: {SERVICE_ACCOUNT_EMAIL}")
    print(f"Ready people: {len(selection.people)}")
    print("Plan includes every ready person. There is no batch cap.")
    print()
    for report in selection.reports:
        spec = report.spec
        print(f"{spec.spreadsheet_name} | {spec.tab} | {spec.ibex or '-'}")
        if report.error:
            print(f"  access: {report.error}")
            continue
        print(
            f"  scanned {report.scanned} | already remarked {report.remarked} | "
            f"blank IBEX {report.blank_ibex} | no name/mobile/email {report.no_identity}"
        )
        print(f"  ready rows {report.ready_rows}")
        if report.blocked:
            parts = ", ".join(f"{reason} {count}" for reason, count in sorted(report.blocked.items()))
            print(f"  left blank: {parts}")
    print()
    print("No form was submitted and no IBEX cell was changed.")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Select blank IBEX rows without submitting.")
    parser.add_argument(
        "command",
        nargs="?",
        choices=("summary", "plan"),
        default="summary",
        help="summary prints counts. plan writes every ready person as JSON for the agent.",
    )
    parser.add_argument(
        "--out",
        default="",
        help="Where to write plan JSON. Required for the plan command. Keep it out of git.",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Optional. Omit it. The plan then includes every ready person.",
    )
    args = parser.parse_args(argv)

    if args.command == "plan" and not args.out:
        print("plan requires --out, for example /tmp/ibex-plan.json", file=sys.stderr)
        return 2
    try:
        selection = select_candidates(sheets_service())
    except SheetsError as exc:
        print(str(exc), file=sys.stderr)
        print(f"Expected secret name: {SECRET_ENV}", file=sys.stderr)
        return 2

    if args.command == "summary":
        _print_summary(selection)
        reachable = any(report.error is None for report in selection.reports)
        return 0 if reachable else 1

    plan = selection.as_plan(limit=args.limit)
    with open(args.out, "w", encoding="utf-8") as handle:
        json.dump(plan, handle, indent=2, ensure_ascii=False)
        handle.write("\n")
    print(
        f"Wrote {plan['batch_people']} people to {args.out}. "
        f"{plan['ready_people']} people are ready. The file contains contact details; do not commit it."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
