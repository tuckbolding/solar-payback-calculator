import csv
import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from solar_calculator import (
    calculate_estimate,
    display_estimate,
    get_sun_hours,
    save_estimate,
)


class SolarCalculatorTests(unittest.TestCase):
    def test_estimate_uses_roof_location_utility_and_bill(self):
        estimate = calculate_estimate(2000, "94103", 250, "PG&E", 3.00)

        self.assertAlmostEqual(estimate["system_kw"], 10)
        self.assertAlmostEqual(estimate["annual_production_kwh"], 14016)
        self.assertLessEqual(estimate["annual_savings"], 250 * 12 * 0.90)
        self.assertGreater(estimate["payback_years"], 0)

    def test_additional_annual_expenses_can_make_savings_zero_or_negative(self):
        baseline = calculate_estimate(500, "93103", 400, "PG&E", 3.00)
        gross_savings = baseline["annual_savings"]

        zero_savings = calculate_estimate(
            500, "93103", 400, "PG&E", 3.00, gross_savings
        )
        negative_savings = calculate_estimate(
            500, "93103", 400, "PG&E", 3.00, gross_savings + 100
        )

        self.assertAlmostEqual(zero_savings["annual_savings"], 0)
        self.assertIsNone(zero_savings["payback_years"])
        self.assertAlmostEqual(negative_savings["annual_savings"], -100)
        self.assertIsNone(negative_savings["payback_years"])

    def test_negative_additional_expenses_are_rejected(self):
        with self.assertRaises(ValueError):
            calculate_estimate(500, "93103", 400, "PG&E", 3.00, -1)

    def test_zero_bill_roof_area_or_cost_per_watt_is_rejected(self):
        cases = {
            "monthly_bill": (500, "93103", 0, "PG&E", 3.00),
            "roof_sqft": (0, "93103", 400, "PG&E", 3.00),
            "cost_per_watt": (500, "93103", 400, "PG&E", 0),
        }
        for field, args in cases.items():
            with self.subTest(field=field):
                with self.assertRaises(ValueError):
                    calculate_estimate(*args)

    def test_invalid_or_unmapped_zip_is_rejected(self):
        for zip_code in ("12345", "9000", "97001"):
            with self.subTest(zip_code=zip_code):
                with self.assertRaises(ValueError):
                    get_sun_hours(zip_code)

    def test_display_highlights_annual_savings_and_payback(self):
        estimate = calculate_estimate(500, "93103", 400, "PG&E", 3.00)
        output = io.StringIO()

        with redirect_stdout(output):
            display_estimate(estimate)

        self.assertIn(
            ">>> Estimated net annual bill savings: $734 <<<", output.getvalue()
        )
        self.assertIn(">>> Simple payback: 10.2 years <<<", output.getvalue())

    def test_display_highlights_unavailable_payback(self):
        estimate = calculate_estimate(500, "93103", 400, "PG&E", 3.00)
        estimate["payback_years"] = None
        output = io.StringIO()

        with redirect_stdout(output):
            display_estimate(estimate)

        self.assertIn(">>> Simple payback: unavailable <<<", output.getvalue())

    def test_csv_saves_header_and_estimate(self):
        estimate = calculate_estimate(1600, "92101", 180, "SDG&E", 3.25)
        with tempfile.TemporaryDirectory() as temporary_directory:
            output_path = Path(temporary_directory) / "estimates.csv"
            save_estimate(estimate, output_path)
            save_estimate(estimate, output_path)

            with output_path.open(newline="", encoding="utf-8") as csv_file:
                rows = list(csv.DictReader(csv_file))
            self.assertEqual(len(rows), 2)
            self.assertEqual(rows[0]["utility"], "SDG&E")
            self.assertTrue(rows[0]["timestamp"])

    def test_csv_adds_expense_column_to_existing_estimates(self):
        previous_estimate = calculate_estimate(1600, "92101", 180, "SDG&E", 3.25)
        estimate_with_expenses = calculate_estimate(
            1600, "92101", 180, "SDG&E", 3.25, 50
        )
        with tempfile.TemporaryDirectory() as temporary_directory:
            output_path = Path(temporary_directory) / "estimates.csv"
            legacy_estimate = {
                key: value
                for key, value in previous_estimate.items()
                if key != "annual_additional_expenses"
            }
            fields = ["timestamp", *legacy_estimate.keys()]
            with output_path.open("w", newline="", encoding="utf-8") as csv_file:
                writer = csv.DictWriter(csv_file, fieldnames=fields)
                writer.writeheader()
                writer.writerow({"timestamp": "previous", **legacy_estimate})

            save_estimate(estimate_with_expenses, output_path)

            with output_path.open(newline="", encoding="utf-8") as csv_file:
                rows = list(csv.DictReader(csv_file))
            self.assertEqual(len(rows), 2)
            self.assertEqual(rows[0]["timestamp"], "previous")
            self.assertEqual(rows[0]["annual_additional_expenses"], "")
            self.assertEqual(rows[1]["annual_additional_expenses"], "50")


if __name__ == "__main__":
    unittest.main()
