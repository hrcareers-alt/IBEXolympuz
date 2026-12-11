"""Header discovery keeps every tab that has a column named IBEX."""

from __future__ import annotations

import unittest

from ibex.headers import map_headers, tab_from_headers
from ibex.select import Person, RowRef, Selection
from ibex.mapping import COLLEGE_GRADUATE


JOBSTREET = [
    "Date",
    "Last Name",
    "First Name",
    "Contact Number",
    "Address",
    "Email",
    "Summary Of BPO Experience",
    "Summary Of None - BPO Experience",
    "Highest Educational Attainment:",
    "",
    "",
    "",
    "",
    "IBEX",
]

MODERN = [
    "Timestamp",
    "Form Title",
    "First Name",
    "Last Name",
    "Active Mobile Number",
    "Email",
    "City Of Residence",
    "",
    "BPO or Callcenter Experience",
    "OTHER EXPERIENCE (NOT CALLCENTER)",
    "Educational ",
]
MODERN.extend([""] * 14)
MODERN.append("IBEX")

CAREER_PLUG = [
    "Timestamp",
    "Form Title",
    "First Name",
    "Last Name",
    "Email Address",
    "Active Mobile Number",
    "Birthdate",
    "City Of Residence",
    "Summary Of BPO Experience",
    "Summary of Other Experience  (NON-BPO)",
    "Highest Educational Attainment:",
    "CNX",
    "Alorica",
    "IBEX",
]

FOUNDEVER = ["Timestamp", "Type", "Company", "Foundever"]


class HeaderTests(unittest.TestCase):
    def test_jobstreet_ibex_is_column_n_and_names_follow_the_header(self):
        mapped = map_headers(JOBSTREET)
        self.assertEqual(mapped["ibex"], "N")
        self.assertEqual(mapped["last_name"], "B")
        self.assertEqual(mapped["first_name"], "C")
        self.assertEqual(mapped["mobile"], "D")
        self.assertEqual(mapped["email"], "F")

    def test_modern_traction_uses_the_candidate_email_not_the_referrer(self):
        headers = MODERN + ["Email Address"]
        mapped = map_headers(headers)
        self.assertEqual(mapped["ibex"], "Z")
        self.assertEqual(mapped["email"], "F")
        self.assertEqual(mapped["first_name"], "C")
        self.assertEqual(mapped["last_name"], "D")

    def test_careerplug_is_included(self):
        spec, problem = tab_from_headers("sheet", "Direct", "CareerPlug PH", CAREER_PLUG)
        self.assertIsNone(problem)
        self.assertEqual(spec.ibex, "N")
        self.assertEqual(spec.first_name, "C")
        self.assertEqual(spec.mobile, "F")
        self.assertEqual(spec.location, "H")

    def test_a_partner_column_that_is_not_named_ibex_is_skipped(self):
        spec, problem = tab_from_headers("sheet", "WebHub", "Foundever - Cebu City", FOUNDEVER)
        self.assertIsNone(spec)
        self.assertIsNone(problem)

    def test_contact_hash_header_with_a_format_note_is_the_mobile(self):
        headers = [
            "First Name:",
            "Last Name:",
            "Contact#:\nFormat: 09XX-XXX-XXXX",
            "IBEX",
        ]
        mapped = map_headers(headers)
        self.assertEqual(mapped["mobile"], "C")
        self.assertEqual(mapped["ibex"], "D")


def _person(tab: str, row: int) -> Person:
    return Person(
        first_name="Juan",
        last_name="Cruz",
        mobile=f"917000{row:04d}",
        email=None,
        email_note=None,
        name_note=None,
        location="Davao",
        site="SM Lanang, Davao",
        attainment=COLLEGE_GRADUATE,
        last_school="N/A",
        experience="Starter",
        bpo_experience=None,
        rows=[RowRef("book", "Direct", tab, tab, row, f"N{row}")],
    )


class RotationTests(unittest.TestCase):
    def test_batch_rotates_across_tabs(self):
        people = [_person("JS Sheet", index) for index in range(1, 6)]
        people.append(_person("CareerPlug PH", 9))
        selection = Selection(reports=[], people=people, target_date="2026-12-13")
        limited = selection.batch(limit=2)
        self.assertEqual([person.rows[0].tab for person in limited], ["JS Sheet", "CareerPlug PH"])
        everyone = selection.batch()
        self.assertEqual(len(everyone), 6)
        self.assertEqual([person.rows[0].tab for person in everyone[:2]], ["JS Sheet", "CareerPlug PH"])


if __name__ == "__main__":
    unittest.main()
