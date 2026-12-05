from datetime import datetime, timezone
import json
from pathlib import Path
import urllib.request

# FRED public CSV endpoint (no API key required)
# CPIAUCNS: Consumer Price Index for All Urban Consumers: All Items in U.S. City Average
# Not Seasonally Adjusted, Index 1982-1984=100, 1913-01-01 to present
FRED_CPI_NSA_CSV = (
    "https://fred.stlouisfed.org/graph/fredgraph.csv?id=CPIAUCNS"
)
OUT_PATH = Path("src/data/inflation.json")


def fetch_monthly_cpi(url: str) -> list[tuple[str, float]]:
    req = urllib.request.Request(url, headers={"User-Agent": "FederalMoneyTools/1.0"})
    with urllib.request.urlopen(req, timeout=25) as resp:
        lines = resp.read().decode("utf-8").splitlines()

    rows: list[tuple[str, float]] = []
    for line in lines[1:]:
        parts = line.strip().split(",")
        if len(parts) != 2:
            continue
        obs_date, raw_val = parts
        if raw_val in ("", "."):
            continue
        rows.append((obs_date, float(raw_val)))

    if not rows:
        raise RuntimeError("No observations returned from FRED CPIAUCNS.")
    return rows


def main() -> None:
    monthly = fetch_monthly_cpi(FRED_CPI_NSA_CSV)
    monthly_map = dict(monthly)

    newest_obs_date = monthly[-1][0]
    latest_date, latest_monthly_cpi = monthly[-1]
    trailing_12m_pct: float | None = None

    # Walk backward until we find the most recent month with an exact prior-year match
    for obs_date, val in reversed(monthly):
        prior_date = f"{int(obs_date[:4]) - 1}{obs_date[4:]}"
        if prior_date in monthly_map:
            latest_date, latest_monthly_cpi = obs_date, val
            trailing_12m_pct = round(((val / monthly_map[prior_date]) - 1) * 100, 2)
            break

    by_year: dict[str, list[float]] = {}
    for obs_date, val in monthly:
        by_year.setdefault(obs_date[:4], []).append(val)

    years = sorted(by_year.keys())
    series = []
    prev_avg: float | None = None
    for y in years:
        vals = by_year[y]
        avg_cpi = sum(vals) / len(vals)
        yoy_pct = round(((avg_cpi / prev_avg) - 1) * 100, 2) if prev_avg else None
        series.append(
            {
                "year": y,
                "cpi_u": round(avg_cpi, 3),
                "yoy_pct": yoy_pct,
                "months_count": len(vals),
            }
        )
        prev_avg = avg_cpi

    first_entry = series[0]
    latest_year_entry = series[-1]
    cumulative_since_1913_pct = round(
        ((latest_year_entry["cpi_u"] / first_entry["cpi_u"]) - 1) * 100, 1
    )
    dollar_1913_today = round(latest_year_entry["cpi_u"] / first_entry["cpi_u"], 2)

    output = {
        "meta": {
            "source": "U.S. BLS via FRED (CPIAUCNS, Not Seasonally Adjusted)",
            "base_period": "1982-1984 = 100",
            "pulled": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
            "start_year": first_entry["year"],
            "latest_year": latest_year_entry["year"],
            "latest_month": newest_obs_date[:7],
        },
        "latest": {
            "month": latest_date[:7],
            "monthly_cpi": round(latest_monthly_cpi, 3),
            "trailing_12m_pct": trailing_12m_pct,
            "latest_year_avg_cpi": latest_year_entry["cpi_u"],
            "latest_year_months": latest_year_entry["months_count"],
            "dollar_1913_today": dollar_1913_today,
            "cumulative_since_1913_pct": cumulative_since_1913_pct,
        },
        "series": series,
    }

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(output, indent=2), encoding="utf-8")
    print(
        f"Wrote {len(series)} annual CPI-U records ({first_entry['year']}-{latest_year_entry['year']}) "
        f"to {OUT_PATH} (12m reference month: {latest_date[:7]} at {latest_monthly_cpi:.3f}, "
        f"12m change: {trailing_12m_pct}%)"
    )


if __name__ == "__main__":
    main()