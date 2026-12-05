from datetime import datetime, timezone
import json
from pathlib import Path
import urllib.request

# FRED public CSV endpoints (Quarterly, no API key required)
FRED_TOTAL_PCT = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=GFDEGDQ188S"
FRED_PUBLIC_PCT = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=FYGFGDQ188S"
FRED_DEBT_M = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=GFDEBTN"
FRED_GDP_B = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=GDP"

OUT_PATH = Path("src/data/debt_to_gdp.json")


def fetch_fred_series(url: str) -> dict[str, float]:
    req = urllib.request.Request(url, headers={"User-Agent": "FederalMoneyTools/1.0"})
    with urllib.request.urlopen(req, timeout=25) as resp:
        lines = resp.read().decode("utf-8").splitlines()

    values: dict[str, float] = {}
    for line in lines[1:]:
        parts = line.strip().split(",")
        if len(parts) != 2:
            continue
        obs_date, raw_val = parts
        if raw_val in ("", "."):
            continue
        values[obs_date] = float(raw_val)
    return values


def format_quarter(date_str: str) -> str:
    year, month = date_str[:4], int(date_str[5:7])
    quarter = (month - 1) // 3 + 1
    return f"{year} Q{quarter}"


def main() -> None:
    total_pct = fetch_fred_series(FRED_TOTAL_PCT)
    public_pct = fetch_fred_series(FRED_PUBLIC_PCT)
    debt_m = fetch_fred_series(FRED_DEBT_M)
    gdp_b = fetch_fred_series(FRED_GDP_B)

    dates = sorted(set(total_pct.keys()) & set(debt_m.keys()) & set(gdp_b.keys()))
    if not dates:
        raise RuntimeError("No overlapping quarterly observations returned from FRED.")

    series = []
    for d in dates:
        pub_val = public_pct.get(d)
        series.append(
            {
                "date": d,
                "quarter": format_quarter(d),
                "total_debt_pct_gdp": round(total_pct[d], 2),
                "public_debt_pct_gdp": round(pub_val, 2) if pub_val is not None else None,
                "total_debt_billions": round(debt_m[d] / 1000, 1),
                "gdp_billions": round(gdp_b[d], 1),
            }
        )

    latest = series[-1]
    peak = max(series, key=lambda r: r["total_debt_pct_gdp"])
    trough = min(series, key=lambda r: r["total_debt_pct_gdp"])

    # YoY percentage-point change (4 quarters prior, if available)
    yoy_pp_change = (
        round(latest["total_debt_pct_gdp"] - series[-5]["total_debt_pct_gdp"], 2)
        if len(series) >= 5
        else None
    )

    # Latest non-null Debt Held by the Public observation
    latest_public = next(
        (r for r in reversed(series) if r["public_debt_pct_gdp"] is not None),
        None,
    )

    output = {
        "meta": {
            "source_total": "OMB / St. Louis Fed via FRED (GFDEGDQ188S)",
            "source_public": "OMB / St. Louis Fed via FRED (FYGFGDQ188S)",
            "source_components": "FRED GFDEBTN (Debt) & BEA GDP",
            "pulled": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
            "start_quarter": series[0]["quarter"],
            "latest_quarter": latest["quarter"],
        },
        "latest": {
            **latest,
            "yoy_pp_change": yoy_pp_change,
            "latest_public_quarter": latest_public["quarter"] if latest_public else None,
            "latest_public_pct_gdp": (
                latest_public["public_debt_pct_gdp"] if latest_public else None
            ),
        },
        "extremes": {
            "peak_quarter": peak["quarter"],
            "peak_pct_gdp": peak["total_debt_pct_gdp"],
            "trough_quarter": trough["quarter"],
            "trough_pct_gdp": trough["total_debt_pct_gdp"],
        },
        "series": series,
    }

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(output, indent=2), encoding="utf-8")
    print(
        f"Wrote {len(series)} quarterly records ({series[0]['quarter']}-{latest['quarter']}) "
        f"to {OUT_PATH} (latest: {latest['total_debt_pct_gdp']}% of GDP; "
        f"peak: {peak['quarter']} at {peak['total_debt_pct_gdp']}%)"
    )


if __name__ == "__main__":
    main()