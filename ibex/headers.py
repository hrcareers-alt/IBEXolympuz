"""Find the IBEX remark column and the candidate fields from a header row."""

from __future__ import annotations

import re

from ibex.sources import TabSpec


def column_letter(index: int) -> str:
    """1-based column index to A1 letters."""
    letters = ""
    while index:
        index, remainder = divmod(index - 1, 26)
        letters = chr(65 + remainder) + letters
    return letters


def normalize_header(value: str) -> str:
    text = (value or "").replace("\n", " ")
    text = re.sub(r"\s+", " ", text).strip().lower()
    return text.rstrip(":").strip()


def _find(headers: list[str], predicates) -> str:
    normalized = [normalize_header(header) for header in headers]
    for predicate in predicates:
        for index, text in enumerate(normalized):
            if text and predicate(text):
                return column_letter(index + 1)
    return ""


def map_headers(headers: list[str]) -> dict[str, str]:
    """Column letters for one tab. Missing fields are empty strings."""
    ibex = ""
    for index, header in enumerate(headers):
        if normalize_header(header) == "ibex":
            ibex = column_letter(index + 1)
            break
    return {
        "ibex": ibex,
        "first_name": _find(headers, [lambda text: text == "first name"]),
        "last_name": _find(headers, [lambda text: text == "last name"]),
        "mobile": _find(
            headers,
            [
                lambda text: text
                in {
                    "contact number",
                    "active mobile number",
                    "contact num",
                    "phone number",
                    "contact#",
                }
                or text.startswith("contact#")
            ],
        ),
        # Prefer the candidate "Email" cell over a later referrer "Email Address".
        "email": _find(
            headers,
            [
                lambda text: text == "email",
                lambda text: text == "email address",
            ],
        ),
        "location": _find(
            headers,
            [lambda text: text in {"address", "city of residence", "location"}],
        ),
        "bpo": _find(
            headers,
            [
                lambda text: text.startswith("summary of bpo")
                or text
                in {
                    "bpo exp",
                    "bpo experience",
                    "bpo or callcenter experience",
                }
            ],
        ),
        "other_exp": _find(
            headers,
            [
                lambda text: "other experience" in text
                or "non-bpo" in text
                or "non bpo" in text
                or "none - bpo" in text
                or text == "other exp"
            ],
        ),
        "education": _find(
            headers,
            [
                lambda text: text.startswith("highest educational")
                or text == "educational"
            ],
        ),
    }


def tab_from_headers(
    spreadsheet_id: str,
    spreadsheet_name: str,
    tab: str,
    headers: list[str],
) -> tuple[TabSpec | None, str | None]:
    """Return a tab when its header row has a column named exactly IBEX.

    The error string is set when IBEX is present but name or mobile columns
    cannot be identified. A tab with no IBEX header returns (None, None).
    """
    mapped = map_headers(headers)
    if not mapped["ibex"]:
        return None, None
    missing = [
        label
        for key, label in (
            ("first_name", "first name"),
            ("last_name", "last name"),
            ("mobile", "mobile"),
        )
        if not mapped[key]
    ]
    spec = TabSpec(
        spreadsheet_id=spreadsheet_id,
        spreadsheet_name=spreadsheet_name,
        tab=tab,
        code=tab,
        ibex=mapped["ibex"],
        first_name=mapped["first_name"],
        last_name=mapped["last_name"],
        mobile=mapped["mobile"],
        email=mapped["email"],
        location=mapped["location"],
        bpo=mapped["bpo"],
        other_exp=mapped["other_exp"],
        education=mapped["education"],
    )
    if missing:
        return spec, "IBEX column found, but the header has no " + ", ".join(missing)
    return spec, None
