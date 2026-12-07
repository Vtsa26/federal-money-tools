from datetime import datetime, timezone
import json
from pathlib import Path
import urllib.request

FRED_CPI_NSA = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=CPIAUCNS"
OUT_PATH = Path("src/data/payroll_tax.json")

# Official SSA OASDI Contribution and Benefit Base (1937-2027)
# Source: https://www.ssa.gov/oact/cola/cbb.html
SSA_WAGE_BASES: dict[int, int] = {
    **{y: 3000 for y in range(1937, 1951)},
    **{y: 3600 for y in range(1951, 1955)},
    **{y: 4200 for y in range(1955, 1959)},
    **{y: 4800 for y in range(1959, 1966)},
    1966: 6600,
    1967: 6600,
    **{y: 7800 for y in range(1968, 1972)},
    1972: 9000,
    1973: 10800,
    1974: 13200,
    1975: 14100,
    1976: 15300,
    1977: 16500,
    1978: 17700,
    1979: 22900,
    1980: 25900,
    1981: 29700,
    1982: 32400,
    1983: 35700,
    1984: 37800,
    1985: 39600,
    1986: 42000,
    1987: 43800,
    1988: 45000,
    1989: 48000,
    1990: 51300,
    1991: 53400,
    1992: 55500,
    1993: 57600,
    1994: 60000,
    1995: 61200,
    1996: 62700,
    1997: 65400,
    1998: 68400,
    1999: 72600,
    2000: 76200,
    2001: 80400,
    2002: 84900,
    2003: 87000,
    2004: 87900,
    2005: 90000,
    2006: 94200,
    2007: 97500,
    2008: 102000,
    2009: 106800,
    2010: 106800,
    2011: 106800,
    2012: 110100,
    2013: 113700,
    2014: 117000,
    2015: 118500,
    2016: 118500,
    2017: 127200,
    2018: 128400,
    2019: 132900,
    2020: 137700,
    2021: 142800,
    2022: 147000,
    2023: 160200,
    2024: 168600,
    2025: 176100,
    2026: 184500,
    2027: 192300,
}


def fetch_fred_cpi_annual(url: str) -> dict[int, float]:
    req = urllib.request.Request(url, headers={"User-Agent": "FederalMoneyTools/1.0"})
    with urllib.request.urlopen(req, timeout=25) as resp:
        lines = resp.read().decode("utf-8").splitlines()

    buckets: dict[int, list[float]] = {}
    for line in lines[1:]:
        parts = line.strip().split(",")
        if len(parts) != 2:
            continue
        obs_date, raw_val = parts
        if raw_val in ("", "."):
            continue
        buckets.setdefault(int(obs_date[:4]), []).append(float(raw_val))

    return {y: sum(vals) / len(vals) for y, vals in buckets.items()}


def employee_oasdi_rate(year: int) -> float | None:
    if year < 1990:
        return None
    if year in (2011, 2012):
        return 4.2
    return 6.2


def main() -> None:
    cpi = fetch_fred_cpi_annual(FRED_CPI_NSA)
    cpi_base_year = max(cpi.keys())
    cpi_base_val = cpi[cpi_base_year]

    years_sorted = sorted(SSA_WAGE_BASES.keys())
    history = []
    prev_cap: int | None = None

    for yr in years_sorted:
        cap = SSA_WAGE_BASES[yr]
        yoy_pct = round(((cap / prev_cap) - 1) * 100, 2) if prev_cap else None
        real_cap = (
            round(cap * (cpi_base_val / cpi[yr]))
            if yr in cpi
            else None
        )
        emp_rate = employee_oasdi_rate(yr)
        max_emp_tax = round(cap * (emp_rate / 100), 2) if emp_rate is not None else None

        history.append(
            {
                "year": str(yr),
                "wage_base": cap,
                "real_wage_base": real_cap,
                "yoy_pct": yoy_pct,
                "employee_oasdi_rate": emp_rate,
                "max_oasdi_employee": max_emp_tax,
            }
        )
        prev_cap = cap

    latest_row = history[-1]
    prev_row = history[-2]
    first_row = history[0]
    calc_years = [r["year"] for r in history if int(r["year"]) >= 2013]

    output = {
        "meta": {
            "source_ssa": "Social Security Administration (OASDI Contribution and Benefit Base, 1937–2027)",
            "source_rates": "Internal Revenue Code §§ 3101, 3111, 1401 (FICA & SECA)",
            "source_cpi": f"U.S. BLS via FRED (CPIAUCNS, {cpi_base_year} dollars)",
            "pulled": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
            "start_year": first_row["year"],
            "latest_year": latest_row["year"],
            "calculator_years": calc_years,
            "real_base_year": str(cpi_base_year),
        },
        "rules": {
            "oasdi_rate_employee": 6.2,
            "oasdi_rate_employer": 6.2,
            "medicare_rate_employee": 1.45,
            "medicare_rate_employer": 1.45,
            "addl_medicare_rate": 0.9,
            "se_taxable_factor": 0.9235,
            "addl_medicare_thresholds": {
                "single": 200000,
                "mfj": 250000,
                "hoh": 200000,
                "mfs": 125000,
            },
        },
        "latest": {
            "year": latest_row["year"],
            "wage_base": latest_row["wage_base"],
            "prev_year": prev_row["year"],
            "prev_wage_base": prev_row["wage_base"],
            "yoy_pct": latest_row["yoy_pct"],
            "max_oasdi_employee": latest_row["max_oasdi_employee"],
            "max_oasdi_self_employed": round(latest_row["wage_base"] * 0.124, 2),
            "first_year_1937_nominal": first_row["wage_base"],
            "first_year_1937_real": first_row["real_wage_base"],
        },
        "history": history,
    }

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(output, indent=2), encoding="utf-8")
    print(
        f"Wrote {len(history)} SSA wage-base years ({first_row['year']}-{latest_row['year']}) "
        f"to {OUT_PATH} (latest {latest_row['year']}: ${latest_row['wage_base']:,}, "
        f"prev {prev_row['year']}: ${prev_row['wage_base']:,}, "
        f"max employee OASDI: ${latest_row['max_oasdi_employee']:,.2f})"
    )


if __name__ == "__main__":
    main()