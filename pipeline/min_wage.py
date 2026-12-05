from datetime import datetime, timezone
import json
from pathlib import Path
import urllib.request

# FRED public CSV endpoints (no API key required)
# FEDMINNFRWG: Federal Minimum Hourly Wage for Nonfarm Workers for the United States
# CPIAUCSL: Consumer Price Index for All Urban Consumers: All Items in U.S. City Average
FRED_MIN_WAGE_CSV = (
    "https://fred.stlouisfed.org/graph/fredgraph.csv?id=FEDMINNFRWG"
)
FRED_CPI_CSV = (
    "https://fred.stlouisfed.org/graph/fredgraph.csv?id=CPIAUCSL"
)
OUT_PATH = Path("src/data/minwage.json")


def fetch_annual_avg_fred(url: str) -> dict[str, float]:
    req = urllib.request.Request(url, headers={"User-Agent": "FederalMoneyTools/1.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        lines = resp.read().decode("utf-8").splitlines()

    by_year: dict[str, list[float]] = {}
    for line in lines[1:]:
        parts = line.strip().split(",")
        if len(parts) != 2:
            continue
        obs_date, raw_val = parts
        if raw_val in ("", "."):
            continue
        year = obs_date[:4]
        by_year.setdefault(year, []).append(float(raw_val))

    return {y: sum(vals) / len(vals) for y, vals in by_year.items() if vals}


def fetch_year_end_fred(url: str) -> dict[str, float]:
    req = urllib.request.Request(url, headers={"User-Agent": "FederalMoneyTools/1.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        lines = resp.read().decode("utf-8").splitlines()

    by_year: dict[str, float] = {}
    for line in lines[1:]:
        parts = line.strip().split(",")
        if len(parts) != 2:
            continue
        obs_date, raw_val = parts
        if raw_val in ("", "."):
            continue
        # Rows are sorted chronologically, so later months overwrite earlier ones
        by_year[obs_date[:4]] = float(raw_val)
    return by_year


def main() -> None:
    nominal_by_year = fetch_year_end_fred(FRED_MIN_WAGE_CSV)
    cpi_by_year = fetch_annual_avg_fred(FRED_CPI_CSV)

    years = sorted(set(nominal_by_year.keys()) & set(cpi_by_year.keys()))
    if not years:
        raise RuntimeError("No overlapping FRED years for minimum wage and CPI-U.")

    latest_year = years[-1]
    latest_cpi = cpi_by_year[latest_year]

    series = []
    for y in years:
        nom = round(nominal_by_year[y], 2)
        cpi = cpi_by_year[y]
        real_latest_dollars = round(nom * (latest_cpi / cpi), 2)
        series.append(
            {
                "year": y,
                "nominal": nom,
                "cpi_u": round(cpi, 2),
                "real_in_latest_dollars": real_latest_dollars,
            }
        )

    peak_entry = max(series, key=lambda r: r["real_in_latest_dollars"])
    latest_entry = series[-1]

    # Representative state-level minimum wage rates (2026 statutory rates, DOL WHD)
    state_benchmarks = [
        {"state": "Washington", "abbr": "WA", "nominal": 17.13, "notes": "Indexed annually to CPI"},
        {"state": "California", "abbr": "CA", "nominal": 16.90, "notes": "Statewide baseline (higher in select sectors/cities)"},
        {"state": "New York (NYC / LI / Westchester)", "abbr": "NY", "nominal": 17.00, "notes": "$16.00 remainder of state"},
        {"state": "Massachusetts", "abbr": "MA", "nominal": 15.00, "notes": "Statutory state rate"},
        {"state": "Florida", "abbr": "FL", "nominal": 15.00, "notes": "Effective Sept 30, 2026"},
        {"state": "Texas", "abbr": "TX", "nominal": 7.25, "notes": "Follows federal statutory floor"},
    ]

    output = {
        "meta": {
            "source_wage": "U.S. DOL / FRED (FEDMINNFRWG)",
            "source_cpi": "U.S. BLS CPI-U via FRED (CPIAUCSL)",
            "source_states": "U.S. DOL Wage and Hour Division (2026 state schedules)",
            "pulled": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
            "vintage": f"CPI-U constant {latest_year} dollars",
            "latest_year": latest_year,
        },
        "latest": latest_entry,
        "peak": peak_entry,
        "state_benchmarks": state_benchmarks,
        "series": series,
    }

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(output, indent=2), encoding="utf-8")
    print(
        f"Wrote {len(series)} annual records to {OUT_PATH} "
        f"(latest: {latest_year}, peak: {peak_entry['year']} at ${peak_entry['real_in_latest_dollars']})"
    )


if __name__ == "__main__":
    main()