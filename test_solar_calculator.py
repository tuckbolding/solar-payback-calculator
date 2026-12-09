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

        self.assertIn(">>> Estimated annual bill savings: $734 <<<", output.getvalue())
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


if __name__ == "__main__":
    unittest.main()
