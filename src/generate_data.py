from pathlib import Path
import numpy as np
import pandas as pd


def generate_multi_partner_dataset(n_rows: int = 3600, seed: int = 113) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    partners = {
        "BlueDart Express":   (91.5, 118, 0.9, 4.55, 0.22),
        "Delhivery Fast":     (87.2, 86,  1.6, 4.30, 0.25),
        "XpressBees Pro":     (83.8, 76,  2.1, 4.15, 0.20),
        "Ecom Courier":       (80.4, 72,  2.6, 3.98, 0.18),
        "Shadowfax LastMile": (85.5, 68,  1.8, 4.22, 0.15),
    }
    p_names = list(partners.keys())
    p_probs = [partners[k][4] for k in p_names]
    tiers = ["Same-Day", "Express", "Standard"]
    zones = ["Metro", "Urban", "Semi-Urban", "Rural"]

    rows = []
    for i in range(n_rows):
        partner = str(rng.choice(p_names, p=p_probs))
        base_otif, base_cost, base_dmg, base_rate, _ = partners[partner]
        tier = str(rng.choice(tiers, p=[0.18, 0.42, 0.40]))
        zone = str(rng.choice(zones, p=[0.36, 0.30, 0.21, 0.13]))

        weight = round(float(np.clip(rng.gamma(1.9, 1.4), 0.2, 18.0)), 2)
        dist_km = round(float(np.clip(rng.normal({"Metro": 24, "Urban": 185, "Semi-Urban": 480, "Rural": 860}[zone], 140), 4, 2100)), 1)
        hub_hops = int(np.clip(1 + {"Metro": 1, "Urban": 2, "Semi-Urban": 3, "Rural": 4}[zone] + (0 if tier == "Same-Day" else 1) + rng.integers(0, 2), 1, 7))
        sla_target = {"Same-Day": 12.0, "Express": 36.0, "Standard": 72.0}[tier] + {"Metro": 0, "Urban": 12, "Semi-Urban": 24, "Rural": 36}[zone]

        pickup_delay = round(float(np.clip(rng.exponential(2.2 if partner != "BlueDart Express" else 1.2), 0.3, 18.0)), 1)
        tier_cost = {"Same-Day": 1.45, "Express": 1.15, "Standard": 0.85}[tier]
        cost_inr = round(float(base_cost * tier_cost + 9.5 * weight + 0.045 * dist_km + rng.normal(0, 8)), 2)

        otif_prob = (base_otif / 100.0) - {"Metro": 0.0, "Urban": 0.03, "Semi-Urban": 0.08, "Rural": 0.14}[zone] - 0.025 * max(0, hub_hops - 3)
        on_time = bool(rng.random() < np.clip(otif_prob, 0.42, 0.98))

        if on_time:
            deliv_hrs = round(float(np.clip(sla_target * rng.uniform(0.55, 0.97), 2.0, sla_target)), 1)
        else:
            deliv_hrs = round(float(sla_target * rng.uniform(1.04, 1.55) + pickup_delay * 0.6), 1)

        first_attempt = bool(rng.random() < (0.93 if zone in ("Metro", "Urban") else 0.79) - (0.08 if not on_time else 0.0))
        damaged = bool(rng.random() < ((base_dmg / 100.0) + 0.004 * hub_hops))
        rating = round(float(np.clip(base_rate - (0.75 if not on_time else 0.0) - (1.4 if damaged else 0.0) + rng.normal(0, 0.32), 1.0, 5.0)), 2)

        rows.append({
            "delivery_id": f"DLV_{i+1:05d}",
            "partner_name": partner,
            "service_tier": tier,
            "region_zone": zone,
            "package_weight_kg": weight,
            "distance_km": dist_km,
            "hub_hops": hub_hops,
            "pickup_delay_hrs": pickup_delay,
            "sla_target_hrs": sla_target,
            "delivery_time_hrs": deliv_hrs,
            "on_time_flag": on_time,
            "cost_per_parcel_inr": cost_inr,
            "first_attempt_success": first_attempt,
            "damaged_flag": damaged,
            "customer_rating": rating,
        })

    return pd.DataFrame(rows)


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    out = root / "data" / "delivery_logistics_multi_partner.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    df = generate_multi_partner_dataset()
    df.to_csv(out, index=False)
    print(f"Generated {out} with shape {df.shape}")


if __name__ == "__main__":
    main()
