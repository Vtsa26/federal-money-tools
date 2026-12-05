from datetime import datetime, timezone
import json
from pathlib import Path
import urllib.request

# FRED public CSV endpoints (BEA NIPA quarterly, Billions of Dollars, SAAR)
FRED_INTEREST_CSV = (
    "https://fred.stlouisfed.org/graph/fredgraph.csv?id=A091RC1Q027SBEA"
)
FRED_RECEIPTS_CSV = (
    "https://fred.stlouisfed.org/graph/fredgraph.csv?id=W006RC1Q027SBEA"
)
OUT_PATH = Path("src/data/interest.json")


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


def format_quarter(date_str: str) -> str:
    year, month = date_str[:4], int(date_str[5:7])
    quarter = (month - 1) // 3 + 1
    return f"{year} Q{quarter}"


def main() -> None:
    interest = fetch_fred_series(FRED_INTEREST_CSV)
    receipts = fetch_fred_series(FRED_RECEIPTS_CSV)

    dates = sorted(set(interest.keys()) & set(receipts.keys()))
    if not dates:
        raise RuntimeError("No overlapping FRED observations returned for interest and tax receipts.")

    series = []
    for d in dates:
        int_b = round(interest[d], 2)
        rec_b = round(receipts[d], 2)
        pct_rec = round((int_b / rec_b) * 100, 2) if rec_b else 0.0
        series.append(
            {
                "date": d,
                "quarter": format_quarter(d),
                "interest_billions": int_b,
                "tax_receipts_billions": rec_b,
                "pct_of_tax_receipts": pct_rec,
            }
        )

    latest = series[-1]
    annual_dollars = latest["interest_billions"] * 1e9
    per_day_millions = round(annual_dollars / 365 / 1e6, 1)
    per_second_dollars = round(annual_dollars / (365 * 86400))

    output = {
        "meta": {
            "source_interest": "U.S. BEA via FRED (A091RC1Q027SBEA)",
            "source_receipts": "U.S. BEA via FRED (W006RC1Q027SBEA)",
            "pulled": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
            "vintage": "quarterly SAAR (Billions of Dollars)",
            "latest_quarter": latest["quarter"],
        },
        "latest": {
            **latest,
            "per_day_millions": per_day_millions,
            "per_second_dollars": per_second_dollars,
        },
        "series": series,
    }

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(output, indent=2), encoding="utf-8")
    print(
        f"Wrote {len(series)} quarterly records to {OUT_PATH} "
        f"(latest: {latest['quarter']} at ${latest['interest_billions']}B annualized)"
    )


if __name__ == "__main__":
    main()