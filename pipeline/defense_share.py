from datetime import datetime, timezone
import json
from pathlib import Path
import urllib.request

FRED_DEFENSE_GDP_CSV = (
    "https://fred.stlouisfed.org/graph/fredgraph.csv?id=A824RE1A156NBEA"
)
FRED_DEFENSE_EXP_CSV = (
    "https://fred.stlouisfed.org/graph/fredgraph.csv?id=G160461A027NBEA"
)
OUT_PATH = Path("src/data/defense.json")


def fetch_fred_series(url: str) -> dict[str, float]:
    req = urllib.request.Request(url, headers={"User-Agent": "FederalMoneyTools/1.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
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


def main() -> None:
    gdp_share = fetch_fred_series(FRED_DEFENSE_GDP_CSV)
    current_exp_b = fetch_fred_series(FRED_DEFENSE_EXP_CSV)

    years = sorted(set(gdp_share.keys()) & set(current_exp_b.keys()))
    if not years:
        raise RuntimeError("No overlapping FRED observations returned for defense series.")

    series = [
        {
            "year": y[:4],
            "date": y,
            "defense_gdp_pct": gdp_share[y],
            "defense_current_exp_billions": current_exp_b[y],
        }
        for y in years
    ]
    latest = series[-1]

    sipri_2025_benchmark = {
        "year": "2025",
        "us_spending_billions_current_usd": 954.0,
        "us_gdp_share_pct": 3.1,
        "nato_2pct_marker": 2.0,
        "nato_3pct_marker": 3.0,
        "source": "SIPRI Military Expenditure Database (April 2026 release)",
    }

    output = {
        "meta": {
            "source_bea_fred": "U.S. BEA via FRED (A824RE1A156NBEA & G160461A027NBEA)",
            "source_sipri": sipri_2025_benchmark["source"],
            "pulled": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
            "vintage": "annual NIPA / SIPRI 2025 release",
            "latest_year": latest["year"],
        },
        "latest": latest,
        "sipri_2025_benchmark": sipri_2025_benchmark,
        "series": series,
    }

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(output, indent=2), encoding="utf-8")
    print(f"Wrote {len(series)} annual records to {OUT_PATH} (latest year: {latest['year']})")


if __name__ == "__main__":
    main()