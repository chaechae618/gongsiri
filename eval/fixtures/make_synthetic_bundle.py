"""Build the synthetic bundle used by eval/checklist_sanity.py.

The company, codes, disclosures, figures and news below are invented. The
bundle copies only the *shape* of a real collector output for a large-cap
with no market-alert designation: routine disclosures (quarterly report,
officer shareholding reports, stock option grants, an IR notice, a
related-party loan) plus one merger completion report, healthy financials,
one daily price row and neutral news.

    python eval/fixtures/make_synthetic_bundle.py
"""
import json
from pathlib import Path

OUT = Path(__file__).parent / "synthetic_largecap_bundle.json"


def disclosure(n: int, date: str, name: str, category: str) -> dict:
    return {
        "rcept_no": f"{date}9{n:05d}",
        "report_nm": name,
        "rcept_dt": date,
        "parsed_text": None,
        "url": None,
        "category": category,
    }


def main() -> None:
    items = [
        ("20260512", "분기보고서 (2026.03)", "quarterly_report"),
        ("20260508", "특수관계인에대한자금대여", "related_party_loan"),
        ("20260508", "합병등종료보고서(합병)", "merger"),
        ("20260506", "기업설명회(IR)개최(안내공시)", "ir_event"),
        ("20260430", "주식매수선택권부여에관한신고", "stock_option"),
        ("20260430", "주식매수선택권부여에관한신고", "stock_option"),
        ("20260428", "주주명부폐쇄기간또는기준일설정", "other"),
        ("20260425", "기타경영사항(자율공시)", "other"),
    ] + [("20260420", "임원ㆍ주요주주특정증권등소유상황보고서", "other")] * 12
    bundle = {
        "company": {"corp_name": "샘플전자(가상)", "stock_code": "000000", "corp_code": "00000000", "market": "KOSPI"},
        "disclosures": [disclosure(i, d, n, c) for i, (d, n, c) in enumerate(items)],
        "financials": {"revenue": 600_000_000_000.0, "operating_income": 130_000_000_000.0,
                       "equity": 7_000_000_000_000.0, "market_cap": None},
        "price_volume": {"daily": [{"date": "20260515", "close": 50000.0, "volume": 900000}],
                         "monthly_return_max": None, "volume_spike_ratio": None},
        "news_docs": [
            {"title": f"샘플전자, 분기 실적 발표 ({i + 1})", "date": "20260514",
             "body": "가상의 회사에 대한 중립적인 실적 기사입니다. 테스트용으로 만든 문장입니다.", "url": None}
            for i in range(10)
        ],
        "parsed_reports": [],
        "missing_fields": [],
    }
    OUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {OUT.name}: {len(bundle['disclosures'])} disclosures, {len(bundle['news_docs'])} news items")


if __name__ == "__main__":
    main()
