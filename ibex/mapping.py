"""Pure field rules for the IBEX pre-job form.

These rules follow the endorsement instructions: blank or N/A education is
College Graduate, undergraduate with no year count is under two years, any
BPO time is Shifter, other work is Adapter, and everything else is Starter.
"""

from __future__ import annotations

import re
import unicodedata
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

MANILA = ZoneInfo("Asia/Manila")

COLLEGE_GRADUATE = "College Graduate (5-year/4-year/3-year Course Graduate)"
POST_GRADUATE = "Post-Graduate (PhD, Masters)"
TWO_YEAR = "2-Year Course Graduate"
HIGH_SCHOOL = "High School Graduate"
K12_GRADUATE = "K12 Graduate"
K12_UNDERGRAD = "K12 Undergraduate"
VOCATIONAL = "Vocational Diploma / Short Course Certificate"
COLLEGE_AT_LEAST_2 = "Completed at least 2 years in college"
COLLEGE_UNDER_2 = "Completed less than 2 years in college"

BPO_BUCKETS: tuple[tuple[int, int, str], ...] = (
    (0, 6, "less than 6 mos"),
    (6, 12, "6 to 12 mos"),
    (12, 24, "12 mos - 23 mos"),
    (24, 36, "24 mos - 35 mos"),
    (36, 48, "36 mos- 47 mos"),
    (48, 60, "48 mos - 59 mos"),
    (60, 72, "60 mos - 71 mos"),
    (72, 84, "72 mos - 83 mos"),
    (84, 96, "84 mos - 95 mos"),
    (96, 108, "96 mos - 107 mos"),
    (108, 120, "108 mos - 119 mos"),
)

LESS_THAN_6 = "less than 6 mos"
MORE_THAN_10_YEARS = "more than 10 years"

# Form option text, including the capital I in "SM CIty BF".
SITES = {
    "Bulacan": "Cyberpark Tower 2, Cubao",
    "Caloocan": "Cyberpark Tower 2, Cubao",
    "Valenzuela": "Cyberpark Tower 2, Cubao",
    "Quezon City": "Cyberpark Tower 2, Cubao",
    "Cavite": "CTP Asean Tower, Alabang",
    "Laguna": "CTP Asean Tower, Alabang",
    "Muntinlupa": "CTP Asean Tower, Alabang",
    "Las Piñas": "SM CIty BF, Parañaque",
    "Parañaque": "SM CIty BF, Parañaque",
    "Pasay": "SM CIty BF, Parañaque",
    "Makati": "Shaw IT Center, Mandaluyong",
    "Manila": "Shaw IT Center, Mandaluyong",
    "Mandaluyong": "Shaw IT Center, Mandaluyong",
    "San Juan": "Shaw IT Center, Mandaluyong",
    "Marikina": "Silver City Bldg., Pasig",
    "Pasig": "Silver City Bldg., Pasig",
    "Pateros": "Silver City Bldg., Pasig",
    "Rizal": "Silver City Bldg., Pasig",
    "Taguig": "Silver City Bldg., Pasig",
    "Bohol": "Alta Citta Mall, Bohol",
    "Davao": "SM Lanang, Davao",
}

# Longer phrases are matched before shorter ones when they start at the same index.
_LOCATION_KEYWORDS: tuple[tuple[str, str], ...] = (
    ("cagayan de oro", "Davao"),
    ("general santos", "Davao"),
    ("puerto princesa", "Manila"),
    ("quezon city", "Quezon City"),
    ("las pinas", "Las Piñas"),
    ("paranaque", "Parañaque"),
    ("mandaluyong", "Mandaluyong"),
    ("valenzuela", "Valenzuela"),
    ("muntinlupa", "Muntinlupa"),
    ("dasmarinas", "Cavite"),
    ("meycauayan", "Bulacan"),
    ("santa rosa", "Laguna"),
    ("san juan", "San Juan"),
    ("tagbilaran", "Bohol"),
    ("caloocan", "Caloocan"),
    ("marikina", "Marikina"),
    ("mandaluyong", "Mandaluyong"),
    ("pampanga", "Bulacan"),
    ("batangas", "Laguna"),
    ("zamboanga", "Davao"),
    ("antipolo", "Rizal"),
    ("palawan", "Manila"),
    ("bulacan", "Bulacan"),
    ("bacoor", "Cavite"),
    ("calamba", "Laguna"),
    ("cainta", "Rizal"),
    ("taguig", "Taguig"),
    ("makati", "Makati"),
    ("manila", "Manila"),
    ("pasay", "Pasay"),
    ("pasig", "Pasig"),
    ("pateros", "Pateros"),
    ("cavite", "Cavite"),
    ("laguna", "Laguna"),
    ("imus", "Cavite"),
    ("rizal", "Rizal"),
    ("bohol", "Bohol"),
    ("davao", "Davao"),
    ("cebu", "Bohol"),
    ("iloilo", "Bohol"),
    ("bacolod", "Bohol"),
    ("gensan", "Davao"),
    ("clark", "Bulacan"),
    ("angeles", "Bulacan"),
    ("cubao", "Quezon City"),
    ("alabang", "Muntinlupa"),
    ("bgc", "Taguig"),
    ("navotas", "Caloocan"),
    ("malabon", "Caloocan"),
    ("binan", "Laguna"),
    ("metro manila", "Manila"),
    ("quezon", "Laguna"),
    ("qc", "Quezon City"),
)

_EMPTY = {
    "",
    "n/a",
    "na",
    "n.a.",
    "none",
    "no",
    "no experience",
    "nil",
    "null",
    "-",
    "--",
    "not specified",
    "not available",
}

_EMAIL_DOMAIN_FIXES = {
    "gmal.com": "gmail.com",
    "gmial.com": "gmail.com",
    "gamil.com": "gmail.com",
    "gnail.com": "gmail.com",
    "gmai.com": "gmail.com",
    "gmail.co": "gmail.com",
    "gmail.con": "gmail.com",
    "yahooo.com": "yahoo.com",
    "yaho.com": "yahoo.com",
    "yahoo.co": "yahoo.com",
    "yahoo.con": "yahoo.com",
    "hotmal.com": "hotmail.com",
    "hotmial.com": "hotmail.com",
    "hotmail.co": "hotmail.com",
    "hotmail.con": "hotmail.com",
    "outloo.com": "outlook.com",
    "outlok.com": "outlook.com",
    "outlook.co": "outlook.com",
    "outlook.con": "outlook.com",
}

_SURNAME_PARTICLE = re.compile(
    r"^(de|dela|del|delos|de los|san|santa|sta\.?|sto\.?|santo)\b",
    re.IGNORECASE,
)


def fold(text: str) -> str:
    normalized = unicodedata.normalize("NFKD", text or "")
    stripped = "".join(ch for ch in normalized if not unicodedata.combining(ch))
    return re.sub(r"\s+", " ", stripped).strip().lower()


def next_business_day(today: date | None = None) -> date:
    """The next Monday–Friday after `today` in Asia/Manila."""
    current = today or datetime.now(MANILA).date()
    nxt = current + timedelta(days=1)
    while nxt.weekday() >= 5:
        nxt += timedelta(days=1)
    return nxt


def normalize_mobile(raw: str) -> str | None:
    """First number only, as 10 digits starting with 9. No padding."""
    if not raw or not str(raw).strip():
        return None
    first = re.split(r"/|,|;|\||\n|\bor\b|\band\b", str(raw), maxsplit=1, flags=re.IGNORECASE)[0]
    digits = re.sub(r"\D", "", first)
    if digits.startswith("0063"):
        digits = digits[4:]
    elif digits.startswith("63") and len(digits) >= 12:
        digits = digits[2:]
    if len(digits) == 11 and digits.startswith("0"):
        digits = digits[1:]
    if len(digits) == 10 and digits.startswith("9"):
        return digits
    return None


def normalize_email(raw: str) -> tuple[str | None, str | None]:
    """Return (email, typo note). A blank cell is (None, None) and is allowed."""
    if not raw or not str(raw).strip():
        return None, None
    token = ""
    for part in re.split(r"[\s,;/|]+", str(raw).strip()):
        if "@" in part:
            token = part.strip().strip("<>\"'").lower()
            break
    if not token:
        return None, "email has no @ sign"
    local, _, domain = token.partition("@")
    fixed_domain = _EMAIL_DOMAIN_FIXES.get(domain, domain)
    if fixed_domain.endswith(".con"):
        fixed_domain = fixed_domain[:-4] + ".com"
    if fixed_domain.endswith(".cm"):
        provider = fixed_domain[:-3]
        if provider in {"gmail", "yahoo", "hotmail", "outlook"}:
            fixed_domain = provider + ".com"
    fixed = f"{local}@{fixed_domain}"
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", fixed):
        return None, "email is not usable"
    note = None
    if fixed != token:
        note = f"{domain} -> {fixed_domain}"
    return fixed, note


def _title_word(word: str) -> str:
    if not word:
        return word
    return word[0].upper() + word[1:].lower()


def title_name(raw: str) -> str:
    text = re.sub(r"\s+", " ", (raw or "").strip())
    if not text:
        return ""
    if text.isupper() or text.islower():
        return " ".join(_title_word(part) for part in text.split(" "))
    return text


def candidate_names(first: str, last: str) -> tuple[str, str, str | None]:
    """Return (first, last, note). Trust column labels except for clear swaps."""
    first_clean = title_name(first)
    last_clean = title_name(last)
    note = None

    if "," in (first or "") and not last_clean:
        surname, given = [title_name(part) for part in str(first).split(",", 1)]
        return given, surname, "split comma from the first-name cell"
    if "," in (last or "") and not first_clean:
        surname, given = [title_name(part) for part in str(last).split(",", 1)]
        return given, surname, "split comma from the last-name cell"

    if first_clean and not last_clean:
        parts = first_clean.split(" ")
        if len(parts) >= 2:
            return parts[0], " ".join(parts[1:]), "split a full name from the first-name cell"
    if last_clean and not first_clean:
        parts = last_clean.split(" ")
        if len(parts) >= 2:
            return parts[0], " ".join(parts[1:]), "split a full name from the last-name cell"

    if (
        first_clean
        and last_clean
        and _SURNAME_PARTICLE.match(first_clean)
        and not _SURNAME_PARTICLE.match(last_clean)
        and len(last_clean.split(" ")) == 1
    ):
        return last_clean, first_clean, "swapped surname particle out of the first-name cell"

    return first_clean, last_clean, note


def _is_empty_experience(text: str) -> bool:
    return fold(text) in _EMPTY


def duration_months(text: str) -> tuple[str, int | None]:
    """Classify a duration cell as absent, zero, duration, or unparsed."""
    raw = (text or "").strip()
    if _is_empty_experience(raw):
        return "absent", None
    compact = re.search(r"(\d+)\s*y\s*(\d+)\s*m\b", raw, flags=re.IGNORECASE)
    years = re.search(r"(\d+)\s*(?:years?|yrs?)\b", raw, flags=re.IGNORECASE)
    months = re.search(r"(\d+)\s*(?:months?|mos?)\b", raw, flags=re.IGNORECASE)
    total = None
    if compact and years is None and months is None:
        total = int(compact.group(1)) * 12 + int(compact.group(2))
    elif years or months:
        total = int(years.group(1)) * 12 if years else 0
        total += int(months.group(1)) if months else 0
    elif re.fullmatch(r"\d+", raw):
        number = int(raw)
        if number == 0:
            return "zero", 0
        return "unparsed", None
    if total is None:
        return "unparsed", None
    if total == 0:
        return "zero", 0
    return "duration", total


def bpo_bucket(months: int) -> str:
    if months >= 120:
        return MORE_THAN_10_YEARS
    for start, end, label in BPO_BUCKETS:
        if start <= months < end:
            return label
    return LESS_THAN_6


def map_experience(bpo: str, other: str) -> tuple[str, str | None]:
    """Return (Starter|Adapter|Shifter, total BPO option or None)."""
    kind, months = duration_months(bpo)
    if kind == "duration" and months is not None:
        return "Shifter", bpo_bucket(months)
    if kind == "unparsed":
        return "Shifter", LESS_THAN_6
    other_kind, _other_months = duration_months(other)
    if other_kind in {"duration", "unparsed"}:
        return "Adapter", None
    return "Starter", None


def _undergrad_attainment(text: str) -> str:
    folded = fold(text)
    if "less than 2" in folded:
        return COLLEGE_UNDER_2
    ordinal = re.search(r"\b([1-5])(?:st|nd|rd|th)\s*year\b", folded)
    if ordinal:
        return COLLEGE_AT_LEAST_2 if int(ordinal.group(1)) >= 3 else COLLEGE_UNDER_2
    years = re.search(r"\b(\d+)\s*(?:years?|yrs?)\b", folded)
    if years and int(years.group(1)) >= 2:
        return COLLEGE_AT_LEAST_2
    if "at least 2" in folded or "two years" in folded:
        return COLLEGE_AT_LEAST_2
    return COLLEGE_UNDER_2


def map_education(text: str) -> tuple[str | None, str, str | None]:
    """Return (attainment, last school, block reason).

    Last school is the education cell itself. Blank and N/A become College
    Graduate with last school N/A. Unrecognized non-empty text is blocked
    instead of being guessed.
    """
    raw = re.sub(r"\s+", " ", (text or "").strip())
    folded = fold(raw)
    if folded in _EMPTY:
        return COLLEGE_GRADUATE, "N/A", None

    if re.search(r"\b(masters?|mba|ph\.?d|doctorate|post[-\s]?graduate)\b", folded):
        return POST_GRADUATE, raw, None
    if re.search(r"\b(undergrad|undergraduate)\b", folded) or "college level" in folded:
        return _undergrad_attainment(raw), raw, None
    if re.search(r"\b(senior high|k-?12|grade\s*12|12th)\b", folded):
        if "undergrad" in folded or re.search(r"\bgrade\s*11\b", folded):
            return K12_UNDERGRAD, raw, None
        return K12_GRADUATE, raw, None
    if "high school" in folded:
        return HIGH_SCHOOL, raw, None
    if re.search(r"\b(vocational|tesda|diploma|short course|certificate)\b", folded):
        return VOCATIONAL, raw, None
    if re.search(r"\b(associate|2-year course|two-year course)\b", folded):
        return TWO_YEAR, raw, None
    if re.search(r"\b(bachelor|college graduate|college grad|b\.?\s*s\.?\b|b\.?\s*a\.?\b)\b", folded):
        return COLLEGE_GRADUATE, raw, None
    return None, raw, "education unclear"


def map_location(text: str) -> tuple[str | None, str | None, str | None]:
    """Return (form location, site, block reason) from a town or address."""
    folded = fold(text)
    if not folded or folded in _EMPTY:
        return None, None, "location missing"

    mall_overrides = (
        ("felcris", "Davao", "Felcris Centrale, Davao"),
        ("lanang", "Davao", "SM Lanang, Davao"),
        ("alta citta", "Bohol", "Alta Citta Mall, Bohol"),
        ("plaza marcela", "Bohol", "Plaza Marcela, Bohol"),
        ("icm cyber", "Bohol", "ICM Cyber City, Bohol"),
    )
    for needle, location, site in mall_overrides:
        if needle in folded:
            return location, site, None

    matches: list[tuple[int, int, str]] = []
    for keyword, location in _LOCATION_KEYWORDS:
        found = re.search(rf"(?<![a-z]){re.escape(keyword)}(?![a-z])", folded)
        if found:
            matches.append((found.start(), -len(keyword), location))
    if not matches:
        return None, None, "location unclear"
    matches.sort()
    location = matches[0][2]
    return location, SITES[location], None
