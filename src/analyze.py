import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy import stats


def run_analysis(project_root: Path | None = None) -> dict:
    root = Path(project_root) if project_root else Path(__file__).resolve().parent.parent
    out_dir = root / "outputs"
    out_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(root / "data" / "delivery_logistics_multi_partner.csv")

    scorecard = (
        df.groupby("partner_name")
        .agg(
            deliveries=("delivery_id", "count"),
            otif_pct=("on_time_flag", lambda s: s.mean() * 100),
            first_attempt_pct=("first_attempt_success", lambda s: s.mean() * 100),
            damage_rate_pct=("damaged_flag", lambda s: s.mean() * 100),
            avg_cost_inr=("cost_per_parcel_inr", "mean"),
            avg_rating=("customer_rating", "mean"),
            avg_pickup_delay_hrs=("pickup_delay_hrs", "mean"),
        )
        .round(2)
        .sort_values("otif_pct", ascending=False)
    )
    scorecard.to_csv(out_dir / "partner_sla_scorecard.csv")

    zone_partner = (df.pivot_table(index="partner_name", columns="region_zone", values="on_time_flag", aggfunc="mean") * 100).round(2)
    zone_partner = zone_partner[["Metro", "Urban", "Semi-Urban", "Rural"]]
    zone_partner.to_csv(out_dir / "partner_zone_otif_matrix.csv")

    hop_summary = (
        df.groupby("hub_hops")
        .agg(deliveries=("delivery_id", "count"), otif_pct=("on_time_flag", lambda s: s.mean() * 100), damage_rate_pct=("damaged_flag", lambda s: s.mean() * 100))
        .round(2)
    )
    hop_summary.to_csv(out_dir / "hub_hops_sla_impact.csv")

    _, partner_p, _, _ = stats.chi2_contingency(pd.crosstab(df["partner_name"], df["on_time_flag"]))
    _, zone_p, _, _ = stats.chi2_contingency(pd.crosstab(df["region_zone"], df["on_time_flag"]))

    sns.set_theme(style="whitegrid", context="notebook")

    # Chart 1: Cost vs OTIF Quadrant & Customer Rating
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.2))
    sc = scorecard.reset_index()
    sns.scatterplot(
        data=sc, x="avg_cost_inr", y="otif_pct", s=340,
        hue="partner_name", palette="deep", ax=axes[0],
    )
    for _, row in sc.iterrows():
        axes[0].text(row["avg_cost_inr"] + 1.5, row["otif_pct"] + 0.35, row["partner_name"].split()[0], fontsize=9, fontweight="bold")
    axes[0].set_xlim(sc["avg_cost_inr"].min() - 12, sc["avg_cost_inr"].max() + 26)
    axes[0].set_ylim(sc["otif_pct"].min() - 3, sc["otif_pct"].max() + 3)
    axes[0].set_title(f"3PL Cost vs. OTIF Quadrant (χ² p = {partner_p:.2e})", fontweight="bold")
    axes[0].set_xlabel("Avg Cost per Parcel (INR)")
    axes[0].set_ylabel("On-Time In-Full (%)")
    axes[0].legend_.remove()

    sns.barplot(data=sc, x="avg_rating", y="partner_name", hue="partner_name", palette="viridis", legend=False, ax=axes[1])
    for idx, val in enumerate(sc["avg_rating"]):
        axes[1].text(val + 0.04, idx, f"{val:.2f} ★", va="center", fontweight="bold")
    axes[1].set_xlim(0, 5.4)
    axes[1].set_title("Mean Customer Delivery Rating by 3PL Partner", fontweight="bold")
    axes[1].set_xlabel("Rating (1–5)")
    axes[1].set_ylabel("")
    plt.tight_layout()
    fig.savefig(out_dir / "partner_otif_cost_quadrant.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    # Chart 2: Partner x Region Zone heatmap
    fig, ax = plt.subplots(figsize=(10.5, 4.8))
    sns.heatmap(zone_partner, annot=True, fmt=".1f", cmap="YlGn", linewidths=0.6, ax=ax, cbar_kws={"label": "OTIF Rate (%)"})
    ax.set_title(f"On-Time Delivery (%) Across Partners & Zones (Zone χ² p = {zone_p:.2e})", fontsize=13, fontweight="bold")
    ax.set_xlabel("Region Zone")
    ax.set_ylabel("")
    plt.tight_layout()
    fig.savefig(out_dir / "partner_zone_sla_heatmap.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    # Chart 3: Hub hops vs OTIF & Damage rate
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.0))
    hs = hop_summary.reset_index()
    sns.lineplot(data=hs, x="hub_hops", y="otif_pct", marker="o", lw=2.5, color="#2563EB", ax=axes[0])
    axes[0].set_title("SLA Compliance Drops as Network Hub Hops Rise", fontweight="bold")
    axes[0].set_xlabel("Sorting Hub Hops")
    axes[0].set_ylabel("OTIF Rate (%)")

    sns.barplot(data=hs, x="hub_hops", y="damage_rate_pct", hue="hub_hops", palette="Reds", legend=False, ax=axes[1])
    for idx, val in enumerate(hs["damage_rate_pct"]):
        axes[1].text(idx, val + 0.1, f"{val:.1f}%", ha="center", fontweight="bold")
    axes[1].set_ylim(0, hs["damage_rate_pct"].max() + 1.2)
    axes[1].set_title("Parcel Damage Rate by Hub Touchpoints", fontweight="bold")
    axes[1].set_xlabel("Sorting Hub Hops")
    axes[1].set_ylabel("Damaged Parcels (%)")
    plt.tight_layout()
    fig.savefig(out_dir / "partner_delay_hub_hops.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    summary = {
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "missing_values": int(df.isna().sum().sum()),
        "overall_otif_pct": round(float(df["on_time_flag"].mean() * 100), 2),
        "top_otif_partner": str(scorecard.index[0]),
        "top_otif_pct": float(scorecard["otif_pct"].iloc[0]),
        "lowest_cost_partner": str(scorecard["avg_cost_inr"].idxmin()),
        "lowest_cost_inr": float(scorecard["avg_cost_inr"].min()),
        "metro_avg_otif_pct": round(float(zone_partner["Metro"].mean()), 2),
        "rural_avg_otif_pct": round(float(zone_partner["Rural"].mean()), 2),
        "partner_chi2_p": float(partner_p),
        "zone_chi2_p": float(zone_p),
    }
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


if __name__ == "__main__":
    print(json.dumps(run_analysis(), indent=2))
