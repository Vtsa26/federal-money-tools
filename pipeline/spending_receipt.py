from datetime import datetime, timezone
import json
from pathlib import Path
import urllib.parse
import urllib.request

API_BASE = (
    "https://api.fiscaldata.treasury.gov/services/api/fiscal_service"
    "/v1/accounting/mts/mts_table_9"
)
OUT_PATH = Path("src/data/spending.json")


def fetch_latest_completed_fy_rows() -> tuple[str, list[dict]]:
    params = urllib.parse.urlencode(
        {
            "filter": "record_calendar_month:eq:09",
            "sort": "-record_date",
            "page[size]": "100",
        }
    )
    url = f"{API_BASE}?{params}"
    req = urllib.request.Request(url, headers={"User-Agent": "FederalMoneyTools/1.0"})
    with urllib.request.urlopen(req, timeout=25) as resp:
        payload = json.loads(resp.read().decode("utf-8"))

    rows = payload.get("data", [])
    if not rows:
        raise RuntimeError("No September records returned from Treasury MTS Table 9.")

    latest_date = rows[0]["record_date"]
    fy_rows = [r for r in rows if r.get("record_date") == latest_date]

    def line_sort_key(row: dict) -> int:
        raw = row.get("src_line_nbr")
        return int(raw) if raw and str(raw).isdigit() else 9999

    fy_rows.sort(key=line_sort_key)
    return latest_date, fy_rows


def parse_amount(raw_val: object) -> float | None:
    if raw_val in (None, "", "null"):
        return None
    try:
        return float(str(raw_val))
    except ValueError:
        return None


def main() -> None:
    latest_date, rows = fetch_latest_completed_fy_rows()
    fiscal_year = rows[0].get("record_fiscal_year") or latest_date[:4]

    section: str | None = None
    total_receipts_raw: float | None = None
    total_outlays_raw: float | None = None
    deficit_raw: float | None = None
    raw_outlay_items: list[tuple[str, float]] = []

    for row in rows:
        desc = (row.get("classification_desc") or "").strip()
        desc_lower = desc.lower()
        amt = parse_amount(row.get("current_fytd_rcpt_outly_amt"))

        if amt is None:
            if "receipt" in desc_lower and "outlay" not in desc_lower and section is None:
                section = "receipts"
            elif "outlay" in desc_lower:
                section = "outlays"
            continue

        if section in (None, "receipts"):
            section = "receipts"
            if desc_lower == "total" or desc_lower.startswith("total "):
                total_receipts_raw = amt
                section = "after_receipts"
            continue

        if section in ("after_receipts", "outlays"):
            section = "outlays"
            if desc_lower == "total" or desc_lower.startswith("total "):
                total_outlays_raw = amt
                section = "done"
            else:
                raw_outlay_items.append((desc, amt))
            continue

        if section == "done" and ("surplus" in desc_lower or "deficit" in desc_lower):
            deficit_raw = amt

    if total_outlays_raw is None or not raw_outlay_items:
        raise RuntimeError("Could not parse Outlays section from MTS Table 9.")

    # Auto-detect whether API returns raw dollars (> 1e11) or millions
    divisor = 1e9 if abs(total_outlays_raw) > 1e11 else 1e3

    total_receipts_b = round((total_receipts_raw or 0.0) / divisor, 2)
    total_outlays_b = round(total_outlays_raw / divisor, 2)
    deficit_b = (
        round(deficit_raw / divisor, 2)
        if deficit_raw is not None
        else round(total_receipts_b - total_outlays_b, 2)
    )

    positive_categories = []
    offsetting_b = 0.0
    for name, raw_amt in raw_outlay_items:
        billions = raw_amt / divisor
        if billions < 0:
            offsetting_b += billions
        else:
            positive_categories.append({"category": name, "billions": round(billions, 2)})

    gross_functional_b = sum(item["billions"] for item in positive_categories)
    positive_categories.sort(key=lambda item: item["billions"], reverse=True)

    for item in positive_categories:
        share_pct = (item["billions"] / gross_functional_b) * 100
        item["share_pct"] = round(share_pct, 2)
        item["per_100"] = round(share_pct, 2)

    output = {
        "meta": {
            "source": "U.S. Treasury Fiscal Data API (Monthly Treasury Statement, Table 9)",
            "pulled": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
            "fiscal_year": f"FY {fiscal_year}",
            "record_date": latest_date,
            "note": (
                "Category shares sum to $100 across positive functional outlays; "
                "Undistributed Offsetting Receipts are reported separately as a net reduction."
            ),
        },
        "summary": {
            "total_outlays_billions": total_outlays_b,
            "total_receipts_billions": total_receipts_b,
            "deficit_billions": deficit_b,
            "gross_functional_outlays_billions": round(gross_functional_b, 2),
            "offsetting_receipts_billions": round(offsetting_b, 2),
        },
        "categories": positive_categories,
    }

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(output, indent=2), encoding="utf-8")
    top = positive_categories[0]
    print(
        f"Wrote {len(positive_categories)} spending categories for FY {fiscal_year} "
        f"(outlays: ${total_outlays_b}B, receipts: ${total_receipts_b}B, "
        f"top: {top['category']} at ${top['per_100']}/$100)"
    )


if __name__ == "__main__":
    main()