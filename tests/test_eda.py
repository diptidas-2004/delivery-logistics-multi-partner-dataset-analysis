from pathlib import Path
from src.analyze import run_analysis


def test_multi_partner_eda():
    root = Path(__file__).resolve().parent.parent
    res = run_analysis(root)
    assert res["rows"] == 3600
    assert res["missing_values"] == 0
    assert res["metro_avg_otif_pct"] > res["rural_avg_otif_pct"]
    for fname in [
        "summary.json",
        "partner_sla_scorecard.csv",
        "partner_zone_otif_matrix.csv",
        "hub_hops_sla_impact.csv",
        "partner_otif_cost_quadrant.png",
        "partner_zone_sla_heatmap.png",
        "partner_delay_hub_hops.png",
    ]:
        assert (root / "outputs" / fname).exists()
