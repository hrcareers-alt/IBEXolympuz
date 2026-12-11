"""Decide which blank IBEX rows are ready to endorse. Never writes or submits."""

from __future__ import annotations

from dataclasses import dataclass, field

from ibex.mapping import (
    candidate_names,
    map_education,
    map_experience,
    map_location,
    next_business_day,
    normalize_email,
    normalize_mobile,
)
from ibex.discover import discover_tabs
from ibex.sheets import SheetsError, batch_columns
from ibex.sources import REMARK, TabSpec


@dataclass
class RowRef:
    spreadsheet_id: str
    spreadsheet_name: str
    tab: str
    code: str
    row_number: int
    ibex_cell: str

    def as_dict(self) -> dict:
        return {
            "spreadsheet_id": self.spreadsheet_id,
            "spreadsheet_name": self.spreadsheet_name,
            "tab": self.tab,
            "code": self.code,
            "row_number": self.row_number,
            "ibex_cell": self.ibex_cell,
        }


@dataclass
class Person:
    first_name: str
    last_name: str
    mobile: str
    email: str | None
    email_note: str | None
    name_note: str | None
    location: str
    site: str
    attainment: str
    last_school: str
    experience: str
    bpo_experience: str | None
    rows: list[RowRef] = field(default_factory=list)

    def as_dict(self) -> dict:
        return {
            "first_name": self.first_name,
            "last_name": self.last_name,
            "mobile": self.mobile,
            "email": self.email,
            "email_note": self.email_note,
            "name_note": self.name_note,
            "location": self.location,
            "site": self.site,
            "attainment": self.attainment,
            "last_school": self.last_school,
            "experience": self.experience,
            "bpo_experience": self.bpo_experience,
            "rows": [row.as_dict() for row in self.rows],
        }


@dataclass
class TabReport:
    spec: TabSpec
    scanned: int = 0
    remarked: int = 0
    blank_ibex: int = 0
    no_identity: int = 0
    ready_rows: int = 0
    blocked: dict[str, int] = field(default_factory=dict)
    error: str | None = None

    def block(self, reason: str) -> None:
        self.blocked[reason] = self.blocked.get(reason, 0) + 1


def _at(values: list[str], index: int) -> str:
    if index < len(values):
        return values[index]
    return ""


def _read_tab(service, spec: TabSpec) -> tuple[TabReport, list[Person]]:
    report = TabReport(spec=spec)
    letters = {
        "first": spec.first_name,
        "last": spec.last_name,
        "mobile": spec.mobile,
        "email": spec.email,
        "location": spec.location,
        "bpo": spec.bpo,
        "other": spec.other_exp,
        "education": spec.education,
        "ibex": spec.ibex,
    }
    requested = [letter for letter in letters.values() if letter]
    fetched = batch_columns(service, spec.spreadsheet_id, spec.tab, requested)
    header = fetched["_headers"][requested.index(spec.ibex)] if spec.ibex in requested else []
    header_text = header[0] if header else ""
    if header_text.strip().lower() != "ibex":
        report.error = f"Column {spec.ibex} header is {header_text!r}, not IBEX. Skipped."
        return report, []

    columns = {
        name: fetched[letter] if letter else []
        for name, letter in letters.items()
    }
    height = max((len(values) for values in columns.values()), default=0)
    report.scanned = height
    people: list[Person] = []
    for index in range(height):
        ibex = _at(columns["ibex"], index)
        if ibex:
            report.remarked += 1
            continue
        report.blank_ibex += 1
        first_raw = _at(columns["first"], index)
        last_raw = _at(columns["last"], index)
        mobile_raw = _at(columns["mobile"], index)
        email_raw = _at(columns["email"], index)
        if not any(cell.strip() for cell in (first_raw, last_raw, mobile_raw, email_raw)):
            report.no_identity += 1
            continue

        row = RowRef(
            spreadsheet_id=spec.spreadsheet_id,
            spreadsheet_name=spec.spreadsheet_name,
            tab=spec.tab,
            code=spec.code,
            row_number=index + 2,
            ibex_cell=f"{spec.ibex}{index + 2}",
        )
        first_name, last_name, name_note = candidate_names(first_raw, last_raw)
        if not first_name or not last_name:
            report.block("name incomplete")
            continue
        mobile = normalize_mobile(mobile_raw)
        if not mobile:
            report.block("mobile unusable")
            continue
        email, email_note = normalize_email(email_raw)
        if email_raw.strip() and email is None:
            report.block("email unusable")
            continue
        location, site, location_block = map_location(_at(columns["location"], index))
        if location_block:
            report.block(location_block)
            continue
        attainment, last_school, education_block = map_education(_at(columns["education"], index))
        if education_block or attainment is None or site is None or location is None:
            report.block(education_block or "education unclear")
            continue
        experience, bpo_experience = map_experience(
            _at(columns["bpo"], index),
            _at(columns["other"], index),
        )
        report.ready_rows += 1
        people.append(
            Person(
                first_name=first_name,
                last_name=last_name,
                mobile=mobile,
                email=email,
                email_note=email_note,
                name_note=name_note,
                location=location,
                site=site,
                attainment=attainment,
                last_school=last_school,
                experience=experience,
                bpo_experience=bpo_experience,
                rows=[row],
            )
        )
    return report, people


def _person_key(person: Person) -> str:
    if person.mobile:
        return f"mobile:{person.mobile}"
    if person.email:
        return f"email:{person.email}"
    return f"name:{person.first_name}|{person.last_name}"


def group_people(people: list[Person]) -> list[Person]:
    """One form per person. Later rows of the same mobile join the first."""
    grouped: dict[str, Person] = {}
    order: list[str] = []
    for person in people:
        key = _person_key(person)
        if key not in grouped:
            grouped[key] = person
            order.append(key)
            continue
        grouped[key].rows.extend(person.rows)
    return [grouped[key] for key in order]


@dataclass
class Selection:
    reports: list[TabReport]
    people: list[Person]
    target_date: str

    def batch(self, limit: int | None = None) -> list[Person]:
        """Every ready person, rotating across tabs. Pass a limit only to take a prefix."""
        buckets: dict[tuple[str, str], list[Person]] = {}
        order: list[tuple[str, str]] = []
        for person in self.people:
            row = person.rows[0] if person.rows else None
            key = (row.spreadsheet_id, row.tab) if row else ("", "")
            if key not in buckets:
                buckets[key] = []
                order.append(key)
            buckets[key].append(person)
        picked: list[Person] = []
        while any(buckets[key] for key in order):
            for key in order:
                if limit is not None and len(picked) >= limit:
                    return picked
                if buckets[key]:
                    picked.append(buckets[key].pop(0))
        return picked

    def as_plan(self, limit: int | None = None) -> dict:
        batch = self.batch(limit)
        return {
            "target_date": self.target_date,
            "remark": REMARK,
            "batch_limit": limit,
            "ready_people": len(self.people),
            "batch_people": len(batch),
            "people": [person.as_dict() for person in batch],
            "tabs": [
                {
                    "code": report.spec.code,
                    "tab": report.spec.tab,
                    "spreadsheet_id": report.spec.spreadsheet_id,
                    "scanned": report.scanned,
                    "remarked": report.remarked,
                    "blank_ibex": report.blank_ibex,
                    "no_identity": report.no_identity,
                    "ready_rows": report.ready_rows,
                    "blocked": report.blocked,
                    "error": report.error,
                }
                for report in self.reports
            ],
        }


def select_candidates(service, tabs: list[tuple[TabSpec, str | None]] | None = None) -> Selection:
    discovered = tabs if tabs is not None else discover_tabs(service)
    reports: list[TabReport] = []
    people: list[Person] = []
    seen_sheets: set[str] = set()
    denied: set[str] = set()
    for spec, problem in discovered:
        if problem:
            report = TabReport(spec=spec, error=problem)
            reports.append(report)
            continue
        if spec.spreadsheet_id in denied:
            report = TabReport(spec=spec)
            report.error = (
                "Spreadsheet is not shared with the service account. "
                "Share it as Editor, then rerun."
            )
            reports.append(report)
            continue
        try:
            report, tab_people = _read_tab(service, spec)
        except SheetsError as exc:
            if spec.spreadsheet_id not in seen_sheets:
                denied.add(spec.spreadsheet_id)
            report = TabReport(spec=spec, error=str(exc))
            tab_people = []
        seen_sheets.add(spec.spreadsheet_id)
        reports.append(report)
        people.extend(tab_people)
    return Selection(
        reports=reports,
        people=group_people(people),
        target_date=next_business_day().isoformat(),
    )
