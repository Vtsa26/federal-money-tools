from datetime import datetime, timezone
import json
from pathlib import Path
import urllib.request

API_URL = (
    "https://api.fiscaldata.treasury.gov/services/api/fiscal_service/"
    "v2/accounting/od/debt_to_penny?page[size]=30&sort=-record_date"
)
OUT_PATH = Path("src/data/debt.json")


def fetch_debt_series() -> list[dict]:
    req = urllib.request.Request(API_URL, headers={"User-Agent": "FederalMoneyTools/1.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        payload = json.loads(resp.read().decode("utf-8"))

    rows = []
    for item in payload.get("data", []):
        gross_raw = item.get("tot_pub_debt_out_amt")
        public_raw = item.get("debt_held_public_amt")
        intragov_raw = item.get("intragov_hold_amt")
        record_date = item.get("record_date")

        if not record_date or gross_raw is None:
            continue

        rows.append(
            {
                "date": record_date,
                "gross": float(gross_raw),
                "public": float(public_raw) if public_raw is not None else None,
                "intragov": float(intragov_raw) if intragov_raw is not None else None,
            }
        )

    rows.sort(key=lambda r: r["date"])
    return rows


def main() -> None:
    series = fetch_debt_series()
    if not series:
        raise RuntimeError("No debt_to_penny records returned from Treasury API.")

    latest = series[-1]
    output = {
        "meta": {
            "source": "Treasury Fiscal Data / Debt to the Penny",
            "pulled": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
            "vintage": "daily",
            "latest_record_date": latest["date"],
        },
        "latest": latest,
        "series": series,
    }

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(output, indent=2), encoding="utf-8")
    print(f"Wrote {len(series)} records to {OUT_PATH} (latest: {latest['date']})")


if __name__ == "__main__":
    main()