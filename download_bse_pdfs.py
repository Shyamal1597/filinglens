"""Download public BSE dividend announcement PDFs for the doc-to-data pipeline.

These are public corporate filings from bseindia.com.
Run: python download_bse_pdfs.py
"""
import time
import urllib.request
from pathlib import Path

OUT = Path(r"C:\Projects\doc-to-data\data\pdfs")
OUT.mkdir(parents=True, exist_ok=True)

PDFS = [
    # --- TCS (3, already downloaded) ---
    ("tcs_board_approves_2nd_interim_div.pdf",
     "https://www.bseindia.com/xml-data/corpfiling/AttachHis/a56421f2-14fb-4122-b747-ed7ac3072d7d.pdf",
     "TCS Board approves second interim dividend"),
    ("tcs_board_outcome_2nd_interim_div.pdf",
     "https://www.bseindia.com/xml-data/corpfiling/AttachHis/7184460f-2b14-493c-ae94-9de56eac3fe4.pdf",
     "TCS Board Meeting Outcome - second interim dividend"),
    ("tcs_payment_date_2nd_interim_div.pdf",
     "https://www.bseindia.com/xml-data/corpfiling/AttachHis/102737a9-ec93-46d0-9938-0010483fa70c.pdf",
     "TCS date of payment of second interim dividend"),

    # --- Infosys (3) ---
    ("infosys_board_approves_div.pdf",
     "https://www.bseindia.com/xml-data/corpfiling/AttachHis/0f7c4fa3-6c9a-497a-921a-e14c20919f86.pdf",
     "Infosys Board approves dividend"),
    ("infosys_financial_results_interim_div.pdf",
     "https://www.bseindia.com/xml-data/corpfiling/AttachHis/26c12463-d44e-4050-bd47-b53cc294b4e0.pdf",
     "Infosys Financial results and interim dividend"),
    ("infosys_board_outcome_div.pdf",
     "https://www.bseindia.com/xml-data/corpfiling/AttachHis/7a7cacec-6e60-4f88-9c95-ad60962ad4d4.pdf",
     "Infosys Board meeting outcome - dividend"),

    # --- ITC ---
    ("itc_dividend_announcement.pdf",
     "https://www.bseindia.com/xml-data/corpfiling/AttachHis/f114b0ae-2d0a-4ff5-9820-0e02449707eb.pdf",
     "ITC dividend announcement"),

    # --- Sammaan Capital (formerly Indiabulls Housing Finance) ---
    ("sammaan_capital_final_div.pdf",
     "https://www.bseindia.com/xml-data/corpfiling/AttachHis/62451d3c-e5e9-4061-979d-f56a8a77be28.pdf",
     "Sammaan Capital final dividend Rs 2.00 per share FY2024"),

    # --- Eicher Motors ---
    ("eicher_motors_div_rs82.pdf",
     "https://www.bseindia.com/xml-data/corpfiling/AttachHis/d17e4c7d-5ef6-4135-b0f3-cc7bb1ca7f09.pdf",
     "Eicher Motors dividend Rs 82 per share"),

    # --- Various companies from BSE search ---
    ("company_2nd_interim_div_rs175.pdf",
     "https://www.bseindia.com/xml-data/corpfiling/AttachHis/bdb86028-0934-499b-b1a0-53c23628c33f.pdf",
     "Second interim dividend Rs 1.75 per share"),

    ("company_final_div_inr055.pdf",
     "https://www.bseindia.com/xml-data/corpfiling/AttachHis/5b084a01-0549-45a4-9273-928dc5c5e958.pdf",
     "Final dividend INR 0.55 per share FY2025-26"),

    ("company_final_div_rs18.pdf",
     "https://www.bseindia.com/xml-data/corpfiling/AttachHis/b9cafc41-7e0c-4f04-a426-b26f865ca5e9.pdf",
     "Final dividend Rs 18 per share on Rs 5 face value"),

    ("company_total_div_rs48.pdf",
     "https://www.bseindia.com/xml-data/corpfiling/AttachHis/19dd605c-2b6b-4084-8dca-9d578a3eb7a0.pdf",
     "Total dividend Rs 48 per share (interim + final)"),

    ("company_final_div_re090.pdf",
     "https://www.bseindia.com/xml-data/corpfiling/AttachHis/e3e66fb6-118b-448c-94e3-fc62a312ab61.pdf",
     "Final dividend Re 0.90 per share on Re 1 face value"),

    ("company_div_rs150.pdf",
     "https://www.bseindia.com/xml-data/corpfiling/AttachHis/d2dcf8d3-a8da-4b0e-a709-043df3d52e56.pdf",
     "Dividend Rs 1.50 per share FY2025-26"),

    ("company_interim_plus_final_div.pdf",
     "https://www.bseindia.com/xml-data/corpfiling/AttachHis/fe7510ea-01e4-4f93-99bd-b41007aebe1d.pdf",
     "Interim Rs 1.95 + final Rs 0.55 per share"),
]

headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

for name, url, desc in PDFS:
    dest = OUT / name
    if dest.exists():
        print(f"  skip (exists): {name}")
        continue
    print(f"  downloading: {name} — {desc}")
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=60) as resp:
            dest.write_bytes(resp.read())
        print(f"    OK ({dest.stat().st_size // 1024} KB)")
    except Exception as e:
        print(f"    FAILED: {e}")
    time.sleep(1)

print(f"\nDone. {len(list(OUT.glob('*.pdf')))} PDFs in {OUT}")
