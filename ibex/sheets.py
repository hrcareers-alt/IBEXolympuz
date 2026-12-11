"""Read traction cells with the injected Google service account."""

from __future__ import annotations

import json
import os
import time

from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from ibex.sources import SECRET_ENV

_SCOPES = ("https://www.googleapis.com/auth/spreadsheets.readonly",)


class SheetsError(RuntimeError):
    pass


def load_credentials():
    raw = os.environ.get(SECRET_ENV, "").strip()
    if not raw:
        raise SheetsError(
            f"{SECRET_ENV} is not set. Add that environment secret for this repo; "
            "do not paste the key into the chat or the repository."
        )
    try:
        info = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise SheetsError(f"{SECRET_ENV} is not valid JSON.") from exc
    if info.get("type") != "service_account" or not info.get("client_email"):
        raise SheetsError(f"{SECRET_ENV} is not a Google service account key.")
    return service_account.Credentials.from_service_account_info(info, scopes=_SCOPES)


def sheets_service():
    return build("sheets", "v4", credentials=load_credentials(), cache_discovery=False)


def execute(request):
    """Run a Sheets request, waiting out a per-minute read quota."""
    delay = 20
    for attempt in range(4):
        try:
            return request.execute()
        except HttpError as exc:
            status = getattr(exc.resp, "status", None)
            if status == 429 and attempt < 3:
                time.sleep(delay)
                delay *= 2
                continue
            raise


def _cells(rows: list) -> list[str]:
    values: list[str] = []
    for row in rows:
        cell = row[0] if row else ""
        values.append(str(cell).strip() if cell is not None else "")
    return values


def batch_columns(service, spreadsheet_id: str, tab: str, columns: list[str]) -> dict[str, list[str]]:
    """One read for several columns. Data starts at row 2. A missing key is a blank column."""
    ranges = [f"'{tab}'!{column}1" for column in columns]
    ranges.extend(f"'{tab}'!{column}2:{column}" for column in columns)
    try:
        request = (
            service.spreadsheets()
            .values()
            .batchGet(spreadsheetId=spreadsheet_id, ranges=ranges, majorDimension="ROWS")
        )
        response = execute(request)
    except HttpError as exc:
        status = getattr(exc.resp, "status", None)
        if status in (403, 404):
            raise SheetsError(
                f"Cannot read {tab} ({spreadsheet_id}). Share the spreadsheet with "
                "the service account as Editor."
            ) from exc
        raise SheetsError(f"Sheets read failed for {tab}.") from exc

    value_ranges = response.get("valueRanges", [])
    if len(value_ranges) != len(ranges):
        raise SheetsError(f"Sheets returned an unexpected range count for {tab}.")
    parsed = [_cells(item.get("values", [])) for item in value_ranges]
    headers = parsed[: len(columns)]
    data = parsed[len(columns) :]
    return {
        column: data[index]
        for index, column in enumerate(columns)
    } | {"_headers": headers}
