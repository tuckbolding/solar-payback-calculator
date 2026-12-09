# California Home Solar Payback Calculator

A standard-library Python command-line calculator for an illustrative estimate
of home solar production, California Net Billing Tariff (often called NEM 3.0)
bill savings, and simple payback.

## Run

```bash
python3 solar_calculator.py
```

Enter total roof area, a California ZIP code, average monthly electric bill,
an optional additional annual expense, utility (PG&E, SCE, or SDG&E), and
installed system cost per watt. The additional expense is deducted from the
estimated annual bill savings, so net savings can be zero or negative. The
estimate can optionally be appended to `solar_estimates.csv` in the current
directory. Net annual bill savings and simple payback are highlighted in the
results.

## Assumptions and limitations

- The ZIP code's first two digits select a broad regional daily sun-hours
  estimate. It is not an address-level shade, orientation, or weather analysis.
- The calculator assumes 25% of the total roof area is suitable for panels,
  50 square feet per installed kW, and an 80% system performance ratio.
- Default utility rates are illustrative assumptions: PG&E $0.42/kWh retail and
  $0.05/kWh exports; SCE $0.36/kWh retail and $0.05/kWh exports; SDG&E
  $0.47/kWh retail and $0.06/kWh exports. These are not live tariff data.
- It assumes 35% of solar generation is used in the home and values remaining
  exports at one flat estimate. Actual Net Billing Tariff export credits vary
  by time of day, season, utility, and applicable tariff vintage; storage and
  load timing can materially change savings.
- Estimated annual savings are capped at 90% of the entered annual bill to
  account approximately for fixed and non-bypassable charges. Actual bills and
  savings will differ.
- System cost is the entered gross installed cost. Additional annual expenses
  are optional and should be entered separately; the simple payback excludes
  financing, maintenance, degradation, tax incentives, utility fixed charges,
  and future rate changes unless included in that expense input. It is an
  estimate, not financial or installation advice.

## Tests

```bash
python3 -m unittest
```