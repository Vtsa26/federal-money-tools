from datetime import datetime, timezone
import json
from pathlib import Path
import urllib.request

OUT_PATH = Path("src/data/tax_brackets.json")

# FRED public CSV endpoints (no API key required)
# IRS SOI Historical Table 23 via FRED (1913–2018) + BLS CPI-U NSA (1913–present)
FRED_TOP_RATE = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=IITTRHB"
FRED_LOW_RATE = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=IITTRLB"
FRED_TOP_BOUND = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=IITTIHB"
FRED_CPI_NSA = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=CPIAUCNS"

RATES_7 = [10, 12, 22, 24, 32, 35, 37]
STATUS_LABELS = {
    "single": "Single",
    "mfj": "Married Filing Jointly",
    "hoh": "Head of Household",
    "mfs": "Married Filing Separately",
}


def make_brackets(caps: list[int]) -> list[dict]:
    """Build 7-bracket schedule from the 6 upper thresholds of the 10%–35% tiers."""
    brackets = []
    lower = 0
    for rate, upper in zip(RATES_7[:-1], caps):
        brackets.append({"rate": rate, "min": lower, "max": upper})
        lower = upper
    brackets.append({"rate": RATES_7[-1], "min": lower, "max": None})
    return brackets


def build_year(
    source: str,
    filing_note: str,
    std_ded: dict[str, int],
    caps: dict[str, list[int]],
) -> dict:
    return {
        "source": source,
        "filing_note": filing_note,
        "statuses": {
            key: {
                "label": STATUS_LABELS[key],
                "standard_deduction": std_ded[key],
                "brackets": make_brackets(caps[key]),
            }
            for key in ("single", "mfj", "hoh", "mfs")
        },
    }


# Official IRS statutory schedules for the modern 7-bracket era (2018–2027)
SCHEDULES = {
    "2018": build_year(
        "IRS Rev. Proc. 2018-18 (TCJA)",
        "First year of the modern 7-bracket structure (filed in spring 2019).",
        {"single": 12000, "mfj": 24000, "hoh": 18000, "mfs": 12000},
        {
            "single": [9525, 38700, 82500, 157500, 200000, 500000],
            "mfj": [19050, 77400, 165000, 315000, 400000, 600000],
            "hoh": [13600, 51800, 82500, 157500, 200000, 500000],
            "mfs": [9525, 38700, 82500, 157500, 200000, 300000],
        },
    ),
    "2019": build_year(
        "IRS Rev. Proc. 2018-57",
        "Applies to income earned in 2019 (returns filed in 2020).",
        {"single": 12200, "mfj": 24400, "hoh": 18350, "mfs": 12200},
        {
            "single": [9700, 39475, 84200, 160725, 204100, 510300],
            "mfj": [19400, 78950, 168400, 321450, 408200, 612350],
            "hoh": [13850, 52850, 84200, 160700, 204100, 510300],
            "mfs": [9700, 39475, 84200, 160725, 204100, 306175],
        },
    ),
    "2020": build_year(
        "IRS Rev. Proc. 2019-44",
        "Applies to income earned in 2020 (returns filed in 2021).",
        {"single": 12400, "mfj": 24800, "hoh": 18650, "mfs": 12400},
        {
            "single": [9875, 40125, 85525, 163300, 207350, 518400],
            "mfj": [19750, 80250, 171050, 326600, 414700, 622050],
            "hoh": [14100, 53700, 85500, 163300, 207350, 518400],
            "mfs": [9875, 40125, 85525, 163300, 207350, 311025],
        },
    ),
    "2021": build_year(
        "IRS Rev. Proc. 2020-45",
        "Applies to income earned in 2021 (returns filed in 2022).",
        {"single": 12550, "mfj": 25100, "hoh": 18800, "mfs": 12550},
        {
            "single": [9950, 40525, 86375, 164925, 209425, 523600],
            "mfj": [19900, 81050, 172750, 329850, 418850, 628300],
            "hoh": [14200, 54200, 86350, 164900, 209400, 523600],
            "mfs": [9950, 40525, 86375, 164925, 209425, 314150],
        },
    ),
    "2022": build_year(
        "IRS Rev. Proc. 2021-45",
        "Applies to income earned in 2022 (returns filed in 2023).",
        {"single": 12950, "mfj": 25900, "hoh": 19400, "mfs": 12950},
        {
            "single": [10275, 41775, 89075, 170050, 215950, 539900],
            "mfj": [20550, 83550, 178150, 340100, 431900, 647850],
            "hoh": [14650, 55900, 89050, 170050, 215950, 539900],
            "mfs": [10275, 41775, 89075, 170050, 215950, 323925],
        },
    ),
    "2023": build_year(
        "IRS Rev. Proc. 2022-38",
        "Applies to income earned in 2023 (returns filed in 2024).",
        {"single": 13850, "mfj": 27700, "hoh": 20800, "mfs": 13850},
        {
            "single": [11000, 44725, 95375, 182100, 231250, 578125],
            "mfj": [22000, 89450, 190750, 364200, 462500, 693750],
            "hoh": [15700, 59850, 95350, 182100, 231250, 578100],
            "mfs": [11000, 44725, 95375, 182100, 231250, 346875],
        },
    ),
    "2024": build_year(
        "IRS Rev. Proc. 2023-34",
        "Applies to income earned in 2024 (returns filed in 2025).",
        {"single": 14600, "mfj": 29200, "hoh": 21900, "mfs": 14600},
        {
            "single": [11600, 47150, 100525, 191950, 243725, 609350],
            "mfj": [23200, 94300, 201050, 383900, 487450, 731200],
            "hoh": [16550, 63100, 100500, 191950, 243700, 609350],
            "mfs": [11600, 47150, 100525, 191950, 243725, 365600],
        },
    ),
    "2025": build_year(
        "IRS Rev. Proc. 2024-40 & P.L. 119-21 (Rev. Proc. 2025-32)",
        "Applies to income earned in 2025 (returns filed in spring 2026).",
        {"single": 15750, "mfj": 31500, "hoh": 23625, "mfs": 15750},
        {
            "single": [11925, 48475, 103350, 197300, 250525, 626350],
            "mfj": [23850, 96950, 206700, 394600, 501050, 751600],
            "hoh": [17000, 64850, 103350, 197300, 250500, 626350],
            "mfs": [11925, 48475, 103350, 197300, 250525, 375800],
        },
    ),
    "2026": build_year(
        "IRS Rev. Proc. 2025-32",
        "Applies to income earned in 2026 (returns filed in spring 2027).",
        {"single": 16100, "mfj": 32200, "hoh": 24150, "mfs": 16100},
        {
            "single": [12400, 50400, 105700, 201775, 256225, 640600],
            "mfj": [24800, 100800, 211400, 403550, 512450, 768700],
            "hoh": [17700, 67450, 105700, 201750, 256200, 640600],
            "mfs": [12400, 50400, 105700, 201775, 256225, 384350],
        },
    ),
    "2027": build_year(
        "IRS Rev. Proc. 2026-35",
        "Applies to income earned in 2027 (returns filed in spring 2028).",
        {"single": 16600, "mfj": 33200, "hoh": 24925, "mfs": 16600},
        {
            "single": [12800, 52025, 109125, 208325, 264550, 661375],
            "mfj": [25600, 104050, 218250, 416650, 529100, 793650],
            "hoh": [18250, 69650, 109100, 208300, 264550, 661350],
            "mfs": [12800, 52025, 109125, 208325, 264550, 396825],
        },
    ),
}


def fetch_fred_annual(url: str, average_monthly: bool = False) -> dict[str, float]:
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
        buckets.setdefault(obs_date[:4], []).append(float(raw_val))

    if average_monthly:
        return {y: sum(vals) / len(vals) for y, vals in buckets.items()}
    return {y: vals[0] for y, vals in buckets.items()}


def main() -> None:
    top_rate_map = fetch_fred_annual(FRED_TOP_RATE)
    low_rate_map = fetch_fred_annual(FRED_LOW_RATE)
    top_bound_map = fetch_fred_annual(FRED_TOP_BOUND)
    cpi_map = fetch_fred_annual(FRED_CPI_NSA, average_monthly=True)

    cpi_base_year = max(cpi_map.keys())
    cpi_base_val = cpi_map[cpi_base_year]

    # Auto-detect whether FRED's 2018 boundary uses MFJ ($600k) or Single ($500k)
    use_mfj_boundary = top_bound_map.get("2018", 600000) >= 550000
    boundary_status = "mfj" if use_mfj_boundary else "single"
    boundary_label = "Married Filing Jointly (post-1948)" if use_mfj_boundary else "Single"

    # Splice 2019–2027 statutory figures after FRED's 2018 cutoff
    for yr in sorted(SCHEDULES.keys()):
        if int(yr) <= 2018:
            continue
        brackets = SCHEDULES[yr]["statuses"][boundary_status]["brackets"]
        top_rate_map[yr] = float(brackets[-1]["rate"])
        low_rate_map[yr] = float(brackets[0]["rate"])
        top_bound_map[yr] = float(brackets[-1]["min"])

    all_years = sorted(top_rate_map.keys())
    history = []
    for yr in all_years:
        top_r = round(top_rate_map[yr], 2)
        low_r = round(low_rate_map[yr], 2) if yr in low_rate_map else None
        bound = round(top_bound_map[yr]) if yr in top_bound_map else None
        real_bound = (
            round(bound * (cpi_base_val / cpi_map[yr]))
            if (bound is not None and yr in cpi_map)
            else None
        )
        history.append(
            {
                "year": yr,
                "top_rate": top_r,
                "low_rate": low_r,
                "top_threshold": bound,
                "real_top_threshold": real_bound,
            }
        )

    peak_top = max(history, key=lambda r: r["top_rate"])
    trough_top = min(history, key=lambda r: r["top_rate"])

    output = {
        "meta": {
            "source_schedules": "Internal Revenue Service (Rev. Proc. 2018-18 through Rev. Proc. 2026-35)",
            "source_history": "IRS SOI via FRED (IITTRHB, IITTRLB, IITTIHB, 1913–2018) + Statutory IRS Schedules (2019–2027)",
            "source_cpi": f"U.S. BLS via FRED (CPIAUCNS, {cpi_base_year} dollars)",
            "boundary_basis": boundary_label,
            "real_base_year": cpi_base_year,
            "updated": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
            "calculator_years": sorted(SCHEDULES.keys()),
            "history_start": history[0]["year"],
            "history_end": history[-1]["year"],
        },
        "stats": {
            "history_years": len(history),
            "peak_top_rate": peak_top["top_rate"],
            "peak_top_year": peak_top["year"],
            "trough_top_rate": trough_top["top_rate"],
            "trough_top_year": trough_top["year"],
        },
        "years": SCHEDULES,
        "history": history,
    }

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(output, indent=2), encoding="utf-8")
    print(
        f"Wrote {len(SCHEDULES)} calculator years (2018–2027) and "
        f"{len(history)} historical rate records ({history[0]['year']}–{history[-1]['year']}) "
        f"to {OUT_PATH} (boundary basis: {boundary_label}; peak top rate: {peak_top['top_rate']}% in {peak_top['year']})"
    )


if __name__ == "__main__":
    main()