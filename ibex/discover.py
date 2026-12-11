"""Open every tab in the four traction workbooks and keep those with an IBEX column."""

from __future__ import annotations

from googleapiclient.errors import HttpError

from ibex.headers import tab_from_headers
from ibex.sheets import SheetsError, execute
from ibex.sources import WORKBOOKS, TabSpec


def _header_rows(service, spreadsheet_id: str, titles: list[str]) -> list[list[str]]:
    rows: list[list[str]] = []
    for start in range(0, len(titles), 25):
        chunk = titles[start : start + 25]
        ranges = [f"'{title}'!1:1" for title in chunk]
        try:
            request = (
                service.spreadsheets()
                .values()
                .batchGet(spreadsheetId=spreadsheet_id, ranges=ranges)
            )
            response = execute(request)
        except HttpError as exc:
            status = getattr(exc.resp, "status", None)
            if status in (403, 404):
                raise SheetsError(
                    f"Cannot read {spreadsheet_id}. Share the spreadsheet with "
                    "the service account as Editor."
                ) from exc
            raise SheetsError(f"Sheets read failed for {spreadsheet_id}.") from exc
        for item in response.get("valueRanges", []):
            values = item.get("values") or []
            header = values[0] if values else []
            rows.append([str(cell) for cell in header])
    if len(rows) != len(titles):
        raise SheetsError(f"Sheets returned an unexpected header count for {spreadsheet_id}.")
    return rows


def discover_tabs(service) -> list[tuple[TabSpec, str | None]]:
    """Every tab whose header row has a column named IBEX, in workbook order."""
    found: list[tuple[TabSpec, str | None]] = []
    for spreadsheet_id, spreadsheet_name in WORKBOOKS:
        try:
            request = (
                service.spreadsheets()
                .get(spreadsheetId=spreadsheet_id, fields="sheets.properties.title")
            )
            meta = execute(request)
        except HttpError as exc:
            status = getattr(exc.resp, "status", None)
            message = (
                f"Cannot read {spreadsheet_name} ({spreadsheet_id}). "
                "Share it with the service account as Editor."
                if status in (403, 404)
                else f"Sheets read failed for {spreadsheet_name}."
            )
            found.append(
                (
                    TabSpec(
                        spreadsheet_id=spreadsheet_id,
                        spreadsheet_name=spreadsheet_name,
                        tab="(workbook)",
                        code=spreadsheet_name,
                        ibex="",
                        first_name="",
                        last_name="",
                        mobile="",
                        email="",
                        location="",
                        bpo="",
                        other_exp="",
                        education="",
                    ),
                    message,
                )
            )
            continue
        titles = [sheet["properties"]["title"] for sheet in meta.get("sheets", [])]
        headers = _header_rows(service, spreadsheet_id, titles)
        for title, header in zip(titles, headers):
            spec, problem = tab_from_headers(spreadsheet_id, spreadsheet_name, title, header)
            if spec is None:
                continue
            found.append((spec, problem))
    return found
