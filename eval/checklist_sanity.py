"""Sanity check for the rule-based checklist on a real data bundle.

The bundle in fixtures/ was collected by the gongsiri collector for Kakao
(035720, KOSPI) in May 2026: 20 DART disclosures, financials, KRX prices,
10 Naver news snippets. The third-party broker report text was removed.

Kakao is a large-cap with no market-alert designation, so a well-behaved
checklist should place it at "normal". The script runs the real bundle and
three controlled variants, each changing one field, to show which inputs
move the score.

    python eval/checklist_sanity.py
"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from backend.analyzer.checklist import (  # noqa: E402
    build_checklist,
    calculate_risk_score,
    classify_risk_level,
)
from backend.schemas.bundle import NormalizedDataBundle  # noqa: E402

FIXTURE = Path(__file__).parent / "fixtures" / "kakao_035720_bundle.json"


def run(name: str, raw: dict) -> None:
    bundle = NormalizedDataBundle(**raw)
    items = build_checklist(bundle)
    score = calculate_risk_score(items)
    print(f"\n## {name}: score {score}, level {classify_risk_level(score)}")
    for item in items:
        evidence = "; ".join(item.evidence[:2])
        print(f"  {item.status:<7} {item.id:<26} {evidence}")


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    raw = json.loads(FIXTURE.read_text(encoding="utf-8"))
    print(f"daily price rows in bundle: {len(raw['price_volume']['daily'])}")
    run("A. real bundle", raw)

    no_merger = copy.deepcopy(raw)
    no_merger["disclosures"] = [
        d for d in no_merger["disclosures"] if d.get("category") != "merger"
    ]
    run("B. same bundle without the one merger completion report", no_merger)

    no_prices = copy.deepcopy(raw)
    no_prices["price_volume"] = {"daily": [], "monthly_return_max": None, "volume_spike_ratio": None}
    run("C. price history removed entirely", no_prices)

    surge = copy.deepcopy(raw)
    surge["price_volume"]["monthly_return_max"] = 60
    surge["price_volume"]["volume_spike_ratio"] = 3.5
    run("D. synthetic surge (+60 % month, 3.5x volume)", surge)


if __name__ == "__main__":
    main()
