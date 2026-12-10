# AI DEVELOPMENT LOG
#
# Copilot Prompt 1: I would like to build a California home solar payback calculator using Python.
# I need to be able to enter a roof's size, location, and electric bill. The program should then estimate solar production, savings under California's current net-billing rules, and the payback period.
# The project must include at least 5 of the following 7 programming features: User input,if, elif, or else decisions, A loop, At least 3 functions that are part of your program, A list or dictionary, Reading/writing a file or working with data, Input validation or error handling
# The program should also contain multiple features instead of doing one simple calculation.
# Copilot Prompt 2: 
# Would you please include a feature that highlights the annual_savings and payback_years for the csv the data is exported too by option.
# Copilot Prompt 3: is it possible to have net negative or 0 annual bill savings?
# It is not possible in the current calculator but in real life could happen if ongoing or other charges outweigh the bill savings.
# Copilot Prompt 4: please add an input to add optional additional expenses that would allow the bill savings to become 0 or less 
# It added an optional additional annual expenses input, defaulting to $0 to make it more realistic.
# Copilot Prompt 5: help suggest a change i could make myself without your help that has low risk of breaking the program and would be a good learning experience for me.
#
# One problem or bug I encountered: Pressing the wrong button when doing the initial commit and push and so I had to start over with a new repository. Additionally, I renamed the repository from "final python project" to "solar-payback-calculator" to be more accurate.
#
# How I fixed it: Started over with new repository and renamed to reflect accuracy.
#
# One change I made myself without Copilot: Added an additional test that validates the calculator rejecting the inputs of a zero monthly bill, zero roof area, and zero cost per watt.
#
# One feature of my project that I am most proud of: The ability to save the calculations to a spreadsheet and for it to work without any problems.

#1. The program estimates Home Solar Payback periods and annual bill savings based on input detailing roof size, electric bills, utility company, and zip code.
#2. One important function is save_estimate(estimate) and print("Estimate saved to solar_estimates.csv.")to export the data to a csv file that keeps track of the calculations in a file easier to organize. 
# Another imortant function is def calculate_estimate(roof_sqft, zip_code, monthly_bill, utility, cost_per_watt): It is the main calculation for determining cost savings.
#3. See above in dev log
#4. Copilot helped me the most with testing and explaining what the functions were doing to give the end calculation. It helped in every way really.

"""Estimate California residential solar production and simple payback."""

import csv
import re
from datetime import datetime
from pathlib import Path
from tempfile import NamedTemporaryFile


UTILITY_ASSUMPTIONS = {
    "PG&E": {"retail_rate": 0.42, "export_rate": 0.05},
    "SCE": {"retail_rate": 0.36, "export_rate": 0.05},
    "SDG&E": {"retail_rate": 0.47, "export_rate": 0.06},
}

# Approximate daily peak-sun-hours by ZIP prefix. These are broad regions,
# not address-level irradiance measurements.
ZIP_PREFIX_SUN_HOURS = {
    "90": 5.4,
    "91": 5.4,
    "92": 5.5,
    "93": 5.6,
    "94": 4.8,
    "95": 5.4,
    "96": 4.8,
}

USABLE_ROOF_FRACTION = 0.25
SQUARE_FEET_PER_KW = 50
PERFORMANCE_RATIO = 0.80
SELF_CONSUMPTION_FRACTION = 0.35
ANNUAL_BILL_OFFSET_LIMIT = 0.90
DEFAULT_COST_PER_WATT = 3.00


def prompt_number(prompt, minimum, maximum=None, default=None):
    """Prompt until a valid number within the requested bounds is entered."""
    while True:
        raw_value = input(prompt).strip()
        if not raw_value and default is not None:
            return default
        try:
            value = float(raw_value)
        except ValueError:
            print("Please enter a number.")
            continue

        if value < minimum or (maximum is not None and value > maximum):
            bound_message = f"at least {minimum}"
            if maximum is not None:
                bound_message += f" and at most {maximum}"
            print(f"Please enter a value {bound_message}.")
            continue
        return value


def get_sun_hours(zip_code):
    """Return a rough daily sun-hours estimate for a California ZIP code."""
    if not re.fullmatch(r"9\d{4}", zip_code):
        raise ValueError("Enter a five-digit California ZIP code beginning with 9.")

    sun_hours = ZIP_PREFIX_SUN_HOURS.get(zip_code[:2])
    if sun_hours is None:
        raise ValueError("No regional solar estimate is available for that ZIP code.")
    return sun_hours


def calculate_estimate(
    roof_sqft,
    zip_code,
    monthly_bill,
    utility,
    cost_per_watt,
    annual_additional_expenses=0,
):
    """Calculate an illustrative production, bill savings, and payback estimate."""
    if roof_sqft <= 0 or monthly_bill <= 0 or cost_per_watt <= 0:
        raise ValueError("Roof size, monthly bill, and cost per watt must be positive.")
    if annual_additional_expenses < 0:
        raise ValueError("Annual additional expenses cannot be negative.")
    if utility not in UTILITY_ASSUMPTIONS:
        raise ValueError(f"Utility must be one of: {', '.join(UTILITY_ASSUMPTIONS)}.")

    sun_hours = get_sun_hours(zip_code)
    rates = UTILITY_ASSUMPTIONS[utility]
    system_kw = roof_sqft * USABLE_ROOF_FRACTION / SQUARE_FEET_PER_KW
    annual_production_kwh = system_kw * sun_hours * 365 * PERFORMANCE_RATIO
    self_used_kwh = annual_production_kwh * SELF_CONSUMPTION_FRACTION
    exported_kwh = annual_production_kwh - self_used_kwh
    annual_bill = monthly_bill * 12
    gross_annual_savings = (
        self_used_kwh * rates["retail_rate"]
        + exported_kwh * rates["export_rate"]
    )
    gross_annual_savings = min(
        gross_annual_savings, annual_bill * ANNUAL_BILL_OFFSET_LIMIT
    )
    annual_savings = gross_annual_savings - annual_additional_expenses
    system_cost = system_kw * 1000 * cost_per_watt
    payback_years = system_cost / annual_savings if annual_savings > 0 else None

    return {
        "zip_code": zip_code,
        "utility": utility,
        "roof_sqft": roof_sqft,
        "monthly_bill": monthly_bill,
        "system_kw": system_kw,
        "annual_production_kwh": annual_production_kwh,
        "annual_additional_expenses": annual_additional_expenses,
        "annual_savings": annual_savings,
        "system_cost": system_cost,
        "payback_years": payback_years,
        "retail_rate": rates["retail_rate"],
        "export_rate": rates["export_rate"],
    }


def save_estimate(estimate, file_path="solar_estimates.csv"):
    """Append an estimate to a CSV file, adding a header for a new file."""
    path = Path(file_path)
    fields = ["timestamp", *estimate.keys()]
    write_header = not path.exists() or path.stat().st_size == 0
    if not write_header:
        with path.open("r", newline="", encoding="utf-8") as csv_file:
            reader = csv.DictReader(csv_file)
            existing_fields = reader.fieldnames
            if existing_fields is None:
                raise ValueError(f"CSV file has no header: {path}")
            missing_fields = [field for field in fields if field not in existing_fields]
            if missing_fields:
                rows = list(reader)
                updated_fields = [*existing_fields, *missing_fields]
                temporary_path = None
                try:
                    with NamedTemporaryFile(
                        "w",
                        newline="",
                        encoding="utf-8",
                        dir=path.parent,
                        delete=False,
                    ) as temporary_file:
                        temporary_path = Path(temporary_file.name)
                        writer = csv.DictWriter(
                            temporary_file, fieldnames=updated_fields
                        )
                        writer.writeheader()
                        writer.writerows(rows)
                        writer.writerow(
                            {
                                "timestamp": datetime.now()
                                .astimezone()
                                .isoformat(),
                                **estimate,
                            }
                        )
                    temporary_path.replace(path)
                finally:
                    if temporary_path is not None and temporary_path.exists():
                        temporary_path.unlink()
                return
        fields = existing_fields

    with path.open("a", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fields)
        if write_header:
            writer.writeheader()
        writer.writerow({"timestamp": datetime.now().astimezone().isoformat(), **estimate})


def display_estimate(estimate):
    """Print the estimate, emphasizing annual savings and payback."""
    print("\nEstimated results (illustrative, not a quote):")
    print(f"  System size: {estimate['system_kw']:.1f} kW")
    print(f"  Annual solar production: {estimate['annual_production_kwh']:,.0f} kWh")
    print(
        f"  Additional annual expenses: "
        f"${estimate['annual_additional_expenses']:,.0f}"
    )
    annual_savings = estimate["annual_savings"]
    savings_display = (
        f"-${abs(annual_savings):,.0f}"
        if annual_savings < 0
        else f"${annual_savings:,.0f}"
    )
    print(
        f"  >>> Estimated net annual bill savings: "
        f"{savings_display} <<<"
    )
    print(f"  Estimated system cost: ${estimate['system_cost']:,.0f}")
    if estimate["payback_years"] is None:
        print("  >>> Simple payback: unavailable <<<")
    else:
        print(f"  >>> Simple payback: {estimate['payback_years']:.1f} years <<<")
    print(
        f"  Assumed export credit: ${estimate['export_rate']:.2f}/kWh "
        "(flat estimate; actual net-billing credits vary by hour and season)"
    )


def main():
    print("California Home Solar Payback Calculator")
    roof_sqft = prompt_number("Total roof area (square feet): ", 1)

    while True:
        zip_code = input("California ZIP code: ").strip()
        try:
            get_sun_hours(zip_code)
        except ValueError as error:
            print(error)
            continue
        break

    monthly_bill = prompt_number("Average monthly electric bill ($): ", 1)
    annual_additional_expenses = prompt_number(
        "Additional annual expenses ($, default 0): ",
        0,
        default=0,
    )
    available_utilities = ", ".join(UTILITY_ASSUMPTIONS)
    while True:
        utility = input(f"Electric utility ({available_utilities}): ").strip().upper()
        if utility in UTILITY_ASSUMPTIONS:
            break
        print(f"Please choose one of: {available_utilities}.")

    cost_per_watt = prompt_number(
        f"Installed system cost per watt ($, default {DEFAULT_COST_PER_WATT:.2f}): ",
        0.01,
        default=DEFAULT_COST_PER_WATT,
    )
    estimate = calculate_estimate(
        roof_sqft,
        zip_code,
        monthly_bill,
        utility,
        cost_per_watt,
        annual_additional_expenses,
    )

    display_estimate(estimate)

    save_answer = input("Append this estimate to solar_estimates.csv? (y/n): ").strip().lower()
    if save_answer in {"y", "yes"}:
        save_estimate(estimate)
        print("Estimate saved to solar_estimates.csv.")


if __name__ == "__main__":
    main()
