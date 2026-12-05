from datetime import datetime, timezone
import json
from pathlib import Path

OUT_PATH = Path("src/data/tax_brackets.json")

# Official IRS statutory schedules:
# - Tax Year 2026: IRS Rev. Proc. 2025-32 (permanent 7-bracket structure under P.L. 119-21)
# - Tax Year 2027: IRS Rev. Proc. 2026-35
SCHEDULES = {
    "2026": {
        "source": "IRS Rev. Proc. 2025-32",
        "filing_note": "Applies to income earned in 2026 (returns filed in spring 2027).",
        "statuses": {
            "single": {
                "label": "Single",
                "standard_deduction": 16100,
                "brackets": [
                    {"rate": 10, "min": 0, "max": 12400},
                    {"rate": 12, "min": 12400, "max": 50400},
                    {"rate": 22, "min": 50400, "max": 105700},
                    {"rate": 24, "min": 105700, "max": 201775},
                    {"rate": 32, "min": 201775, "max": 256225},
                    {"rate": 35, "min": 256225, "max": 640600},
                    {"rate": 37, "min": 640600, "max": None},
                ],
            },
            "mfj": {
                "label": "Married Filing Jointly",
                "standard_deduction": 32200,
                "brackets": [
                    {"rate": 10, "min": 0, "max": 24800},
                    {"rate": 12, "min": 24800, "max": 100800},
                    {"rate": 22, "min": 100800, "max": 211400},
                    {"rate": 24, "min": 211400, "max": 403550},
                    {"rate": 32, "min": 403550, "max": 512450},
                    {"rate": 35, "min": 512450, "max": 768700},
                    {"rate": 37, "min": 768700, "max": None},
                ],
            },
            "hoh": {
                "label": "Head of Household",
                "standard_deduction": 24150,
                "brackets": [
                    {"rate": 10, "min": 0, "max": 17700},
                    {"rate": 12, "min": 17700, "max": 67450},
                    {"rate": 22, "min": 67450, "max": 105700},
                    {"rate": 24, "min": 105700, "max": 201750},
                    {"rate": 32, "min": 201750, "max": 256200},
                    {"rate": 35, "min": 256200, "max": 640600},
                    {"rate": 37, "min": 640600, "max": None},
                ],
            },
            "mfs": {
                "label": "Married Filing Separately",
                "standard_deduction": 16100,
                "brackets": [
                    {"rate": 10, "min": 0, "max": 12400},
                    {"rate": 12, "min": 12400, "max": 50400},
                    {"rate": 22, "min": 50400, "max": 105700},
                    {"rate": 24, "min": 105700, "max": 201775},
                    {"rate": 32, "min": 201775, "max": 256225},
                    {"rate": 35, "min": 256225, "max": 384350},
                    {"rate": 37, "min": 384350, "max": None},
                ],
            },
        },
    },
    "2027": {
        "source": "IRS Rev. Proc. 2026-35",
        "filing_note": "Applies to income earned in 2027 (returns filed in spring 2028).",
        "statuses": {
            "single": {
                "label": "Single",
                "standard_deduction": 16600,
                "brackets": [
                    {"rate": 10, "min": 0, "max": 12800},
                    {"rate": 12, "min": 12800, "max": 52025},
                    {"rate": 22, "min": 52025, "max": 109125},
                    {"rate": 24, "min": 109125, "max": 208325},
                    {"rate": 32, "min": 208325, "max": 264550},
                    {"rate": 35, "min": 264550, "max": 661375},
                    {"rate": 37, "min": 661375, "max": None},
                ],
            },
            "mfj": {
                "label": "Married Filing Jointly",
                "standard_deduction": 33200,
                "brackets": [
                    {"rate": 10, "min": 0, "max": 25600},
                    {"rate": 12, "min": 25600, "max": 104050},
                    {"rate": 22, "min": 104050, "max": 218250},
                    {"rate": 24, "min": 218250, "max": 416650},
                    {"rate": 32, "min": 416650, "max": 529100},
                    {"rate": 35, "min": 529100, "max": 793650},
                    {"rate": 37, "min": 793650, "max": None},
                ],
            },
            "hoh": {
                "label": "Head of Household",
                "standard_deduction": 24925,
                "brackets": [
                    {"rate": 10, "min": 0, "max": 18250},
                    {"rate": 12, "min": 18250, "max": 69650},
                    {"rate": 22, "min": 69650, "max": 109100},
                    {"rate": 24, "min": 109100, "max": 208300},
                    {"rate": 32, "min": 208300, "max": 264550},
                    {"rate": 35, "min": 264550, "max": 661350},
                    {"rate": 37, "min": 661350, "max": None},
                ],
            },
            "mfs": {
                "label": "Married Filing Separately",
                "standard_deduction": 16600,
                "brackets": [
                    {"rate": 10, "min": 0, "max": 12800},
                    {"rate": 12, "min": 12800, "max": 52025},
                    {"rate": 22, "min": 52025, "max": 109125},
                    {"rate": 24, "min": 109125, "max": 208325},
                    {"rate": 32, "min": 208325, "max": 264550},
                    {"rate": 35, "min": 264550, "max": 396825},
                    {"rate": 37, "min": 396825, "max": None},
                ],
            },
        },
    },
}


def main() -> None:
    output = {
        "meta": {
            "source": "Internal Revenue Service (Rev. Proc. 2025-32 & Rev. Proc. 2026-35)",
            "updated": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
            "years": list(SCHEDULES.keys()),
        },
        "years": SCHEDULES,
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(output, indent=2), encoding="utf-8")
    print(f"Wrote IRS federal tax bracket schedules ({', '.join(SCHEDULES.keys())}) to {OUT_PATH}")


if __name__ == "__main__":
    main()