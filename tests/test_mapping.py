"""Rules for phones, names, education, experience, sites, and the target date."""

from __future__ import annotations

import unittest
from datetime import date

from ibex.mapping import (
    COLLEGE_AT_LEAST_2,
    COLLEGE_GRADUATE,
    COLLEGE_UNDER_2,
    HIGH_SCHOOL,
    K12_GRADUATE,
    POST_GRADUATE,
    VOCATIONAL,
    bpo_bucket,
    candidate_names,
    map_education,
    map_experience,
    map_location,
    next_business_day,
    normalize_email,
    normalize_mobile,
)
from ibex.select import Person, RowRef, group_people


class PhoneTests(unittest.TestCase):
    def test_strips_country_and_trunk_prefix(self):
        self.assertEqual(normalize_mobile("09081234466"), "9081234466")
        self.assertEqual(normalize_mobile("+63 908-123-4466"), "9081234466")
        self.assertEqual(normalize_mobile("639081234466"), "9081234466")

    def test_uses_only_the_first_number(self):
        self.assertEqual(normalize_mobile("09171234567 / 09998887777"), "9171234567")

    def test_does_not_pad_a_short_number(self):
        self.assertIsNone(normalize_mobile("912345678"))
        self.assertIsNone(normalize_mobile("8123456789"))
        self.assertIsNone(normalize_mobile(""))


class EmailTests(unittest.TestCase):
    def test_fixes_obvious_domain_typos(self):
        email, note = normalize_email("Person@Gmal.com")
        self.assertEqual(email, "person@gmail.com")
        self.assertEqual(note, "gmal.com -> gmail.com")

    def test_keeps_the_first_address(self):
        email, note = normalize_email("a@yahoo.com; b@gmail.com")
        self.assertEqual(email, "a@yahoo.com")
        self.assertIsNone(note)

    def test_blank_is_allowed(self):
        self.assertEqual(normalize_email("  "), (None, None))

    def test_rejects_unusable_text(self):
        email, note = normalize_email("not-an-email")
        self.assertIsNone(email)
        self.assertEqual(note, "email has no @ sign")


class NameTests(unittest.TestCase):
    def test_trusts_labeled_columns(self):
        self.assertEqual(candidate_names("MARY ANN", "REYES"), ("Mary Ann", "Reyes", None))

    def test_swaps_a_surname_particle_in_the_first_name(self):
        first, last, note = candidate_names("dela cruz", "juan")
        self.assertEqual((first, last), ("Juan", "Dela Cruz"))
        self.assertIn("swapped", note or "")

    def test_splits_a_comma_form(self):
        self.assertEqual(candidate_names("", "Cruz, Juan")[:2], ("Juan", "Cruz"))


class EducationTests(unittest.TestCase):
    def test_blank_and_na_are_college_graduate(self):
        self.assertEqual(map_education("")[0], COLLEGE_GRADUATE)
        self.assertEqual(map_education("N/A")[0], COLLEGE_GRADUATE)
        self.assertEqual(map_education("Not Specified")[0], COLLEGE_GRADUATE)

    def test_degree_titles_are_college_graduate_and_kept_as_the_school_text(self):
        attainment, school, block = map_education("Bachelor of Science in Nursing")
        self.assertEqual(attainment, COLLEGE_GRADUATE)
        self.assertEqual(school, "Bachelor of Science in Nursing")
        self.assertIsNone(block)

    def test_undergrad_without_years_is_under_two_years(self):
        self.assertEqual(map_education("Undergraduate")[0], COLLEGE_UNDER_2)
        self.assertEqual(map_education("BS HRM (2nd Year Undergraduate)")[0], COLLEGE_UNDER_2)
        self.assertEqual(map_education("3rd year undergraduate")[0], COLLEGE_AT_LEAST_2)

    def test_other_clear_levels(self):
        self.assertEqual(map_education("Senior High School Graduate")[0], K12_GRADUATE)
        self.assertEqual(map_education("High School Graduate")[0], HIGH_SCHOOL)
        self.assertEqual(map_education("Master of Arts")[0], POST_GRADUATE)
        self.assertEqual(map_education("Diploma in Office Management")[0], VOCATIONAL)

    def test_unknown_text_is_not_guessed(self):
        attainment, _school, block = map_education("Some unrecognized course")
        self.assertIsNone(attainment)
        self.assertEqual(block, "education unclear")


class ExperienceTests(unittest.TestCase):
    def test_zero_bpo_and_no_other_work_is_starter(self):
        self.assertEqual(map_experience("0 years 0 months", "N/A"), ("Starter", None))
        self.assertEqual(map_experience("None", ""), ("Starter", None))
        self.assertEqual(map_experience("0y 0m", "0"), ("Starter", None))

    def test_bpo_lengths_use_the_form_buckets(self):
        self.assertEqual(map_experience("4 months", "")[1], "less than 6 mos")
        self.assertEqual(map_experience("9 months", "")[1], "6 to 12 mos")
        self.assertEqual(map_experience("1 year", "")[1], "12 mos - 23 mos")
        self.assertEqual(map_experience("1 year 8 months", "")[1], "12 mos - 23 mos")
        self.assertEqual(map_experience("2 years", "")[1], "24 mos - 35 mos")
        self.assertEqual(map_experience("2 Years, 10 Months", "")[1], "24 mos - 35 mos")
        self.assertEqual(map_experience("3 years", "")[1], "36 mos- 47 mos")
        self.assertEqual(map_experience("5 years 10 months", "")[1], "60 mos - 71 mos")
        self.assertEqual(bpo_bucket(130), "more than 10 years")

    def test_bpo_without_a_length_is_under_six_months(self):
        self.assertEqual(map_experience("call center", "retail"), ("Shifter", "less than 6 mos"))

    def test_other_work_without_bpo_is_adapter(self):
        self.assertEqual(map_experience("None", "2 years"), ("Adapter", None))
        self.assertEqual(map_experience("0", "barista"), ("Adapter", None))


class LocationTests(unittest.TestCase):
    def test_named_towns_use_the_form_site_list(self):
        self.assertEqual(map_location("Quezon City")[:2], ("Quezon City", "Cyberpark Tower 2, Cubao"))
        self.assertEqual(map_location("Imus, Cavite")[:2], ("Cavite", "CTP Asean Tower, Alabang"))
        self.assertEqual(
            map_location("Parañaque"),
            ("Parañaque", "SM CIty BF, Parañaque", None),
        )

    def test_nearest_listed_site_outside_the_dropdown(self):
        self.assertEqual(map_location("Cebu City")[0], "Bohol")
        self.assertEqual(map_location("Cagayan de Oro")[0], "Davao")
        self.assertEqual(map_location("Felcris Centrale, Davao City")[1], "Felcris Centrale, Davao")

    def test_unknown_town_is_left_blank(self):
        self.assertEqual(map_location("A town we do not map")[2], "location unclear")


class DateTests(unittest.TestCase):
    def test_next_business_day_skips_the_weekend(self):
        self.assertEqual(next_business_day(date(2026, 12, 8)), date(2026, 12, 9))
        self.assertEqual(next_business_day(date(2026, 12, 11)), date(2026, 12, 14))
        self.assertEqual(next_business_day(date(2026, 12, 12)), date(2026, 12, 14))


class GroupTests(unittest.TestCase):
    def test_same_mobile_is_one_person(self):
        def person(row: int) -> Person:
            return Person(
                first_name="Juan",
                last_name="Cruz",
                mobile="9171234567",
                email=None,
                email_note=None,
                name_note=None,
                location="Davao",
                site="SM Lanang, Davao",
                attainment=COLLEGE_GRADUATE,
                last_school="N/A",
                experience="Starter",
                bpo_experience=None,
                rows=[
                    RowRef("sheet", "name", "JOBSTREET 2", "JOBSTREET 2", row, f"N{row}")
                ],
            )

        grouped = group_people([person(10), person(40)])
        self.assertEqual(len(grouped), 1)
        self.assertEqual([row.row_number for row in grouped[0].rows], [10, 40])


if __name__ == "__main__":
    unittest.main()
