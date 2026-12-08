"""Risk model checks: metrics sane, top-risk list sorted and bounded."""
import json
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RISK = os.path.join(HERE, "analysis", "risk.json")


def test_risk_file():
    r = json.load(open(RISK))
    assert r["test_roc_auc"] >= 0.80
    assert r["test_n"] == 368
    assert r["n_current_employees"] == 1233
    assert r["n_high_risk"] + r["n_medium_risk"] <= 1233
    assert r["n_high_risk"] == 174
    assert r["n_medium_risk"] == 242
    assert r["high_risk_replacement_cost"] > 5_000_000


def test_top_risk_sorted_and_bounded():
    r = json.load(open(RISK))
    top = r["top_risk"]
    assert len(top) == 25
    scores = [t["risk"] for t in top]
    assert scores == sorted(scores, reverse=True)
    assert all(0.0 <= s <= 1.0 for s in scores)
    assert top[0]["risk"] > 0.9
    for t in top:
        assert t["replacement_cost"] == round(0.5 * t["monthly_income"] * 12, 2)
