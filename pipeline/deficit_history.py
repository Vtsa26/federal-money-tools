from datetime import datetime, timezone
import json
from pathlib import Path
import urllib.request

# FRED public CSV endpoints (no API key required)
# FYFSD / FYFR / FYONET: Millions of Dollars, Annual Fiscal Year (1901–present)
# FYFSGDA188S: Percent of GDP, Annual (1929–present)
# CPIAUCNS: Monthly CPI-U NSA (1913–present) for real-dollar adjustments
FRED_BALANCE_M = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=FYFSD"
FRED_RECEIPTS_M = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=FYFR"
FRED_OUTLAYS_M = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=FYONET"
FRED_PCT_GDP = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=FYFSGDA188S"
FRED_CPI_NSA = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=CPIAUCNS"

OUT_PATH = Path("src/data/deficit.json")


def fetch_by_year(url: str, average_monthly: bool = False) -> dict[str, float]:
    req = urllib.request.Request(url, headers={"User-Agent": "FederalMoneyTools/1.0"})
    with urllib.request.urlopen(req, timeout=25) as resp:
        lines = resp.read().decode("utf-8").splitlines()

    buckets: dict[str, list[float]] = {}
    for line in lines[1:]:
        parts = line.strip().split(",")
        if len(parts) != 2:
            continue
        obs_date, raw_val = parts
        if raw_val in ("", "."):
            continue
        year = obs_date[:4]
        buckets.setdefault(year, []).append(float(raw_val))

    if average_monthly:
        return {y: sum(vals) / len(vals) for y, vals in buckets.items()}
    return {y: vals[0] for y, vals in buckets.items()}


def main() -> None:
    balance_m = fetch_by_year(FRED_BALANCE_M)
    receipts_m = fetch_by_year(FRED_RECEIPTS_M)
    outlays_m = fetch_by_year(FRED_OUTLAYS_M)
    pct_gdp = fetch_by_year(FRED_PCT_GDP)
    cpi_annual = fetch_by_year(FRED_CPI_NSA, average_monthly=True)

    years = sorted(set(balance_m.keys()) & set(receipts_m.keys()) & set(outlays_m.keys()))
    if not years:
        raise RuntimeError("No overlapping fiscal-year observations returned from FRED.")

    cpi_latest_year = max(cpi_annual.keys())
    cpi_latest_val = cpi_annual[cpi_latest_year]

    series = []
    for y in years:
        bal_b = round(balance_m[y] / 1000, 2)
        rec_b = round(receipts_m[y] / 1000, 2)
        out_b = round(outlays_m[y] / 1000, 2)
        gdp_share = round(pct_gdp[y], 2) if y in pct_gdp else None
        real_bal_b = (
            round(bal_b * (cpi_latest_val / cpi_annual[y]), 2)
            if y in cpi_annual
            else None
        )
        series.append(
            {
                "year": y,
                "receipts_billions": rec_b,
                "outlays_billions": out_b,
                "balance_billions": bal_b,
                "real_balance_billions": real_bal_b,
                "pct_of_gdp": gdp_share,
            }
        )

    latest = series[-1]
    latest_gdp_row = next(
        (r for r in reversed(series) if r["pct_of_gdp"] is not None),
        None,
    )
    surplus_rows = [r for r in series if r["balance_billions"] > 0]
    deficit_rows = [r for r in series if r["balance_billions"] < 0]
    last_surplus = surplus_rows[-1] if surplus_rows else None

    worst_nominal = min(series, key=lambda r: r["balance_billions"])
    real_candidates = [r for r in series if r["real_balance_billions"] is not None]
    worst_real = min(real_candidates, key=lambda r: r["real_balance_billions"])
    gdp_candidates = [r for r in series if r["pct_of_gdp"] is not None]
    worst_gdp = min(gdp_candidates, key=lambda r: r["pct_of_gdp"])

    output = {
        "meta": {
            "source_fiscal": "U.S. OMB / Treasury via FRED (FYFSD, FYFR, FYONET)",
            "source_gdp_share": "OMB / St. Louis Fed via FRED (FYFSGDA188S)",
            "source_cpi": f"U.S. BLS via FRED (CPIAUCNS, {cpi_latest_year} dollars)",
            "pulled": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
            "start_year": series[0]["year"],
            "latest_year": latest["year"],
            "real_base_year": cpi_latest_year,
        },
        "latest": {
            **latest,
            "latest_gdp_year": latest_gdp_row["year"] if latest_gdp_row else None,
            "latest_pct_of_gdp": latest_gdp_row["pct_of_gdp"] if latest_gdp_row else None,
        },
        "stats": {
            "total_years": len(series),
            "surplus_years": len(surplus_rows),
            "deficit_years": len(deficit_rows),
            "last_surplus_year": last_surplus["year"] if last_surplus else None,
            "last_surplus_billions": (
                last_surplus["balance_billions"] if last_surplus else None
            ),
            "worst_nominal_year": worst_nominal["year"],
            "worst_nominal_billions": worst_nominal["balance_billions"],
            "worst_real_year": worst_real["year"],
            "worst_real_billions": worst_real["real_balance_billions"],
            "worst_gdp_year": worst_gdp["year"],
            "worst_gdp_pct": worst_gdp["pct_of_gdp"],
        },
        "series": series,
    }

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(output, indent=2), encoding="utf-8")
    print(
        f"Wrote {len(series)} fiscal-year records ({series[0]['year']}-{latest['year']}) "
        f"to {OUT_PATH} (latest FY {latest['year']}: ${latest['balance_billions']}B; "
        f"last surplus: FY {last_surplus['year'] if last_surplus else 'N/A'})"
    )


if __name__ == "__main__":
    main()