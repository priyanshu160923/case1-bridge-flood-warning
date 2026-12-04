"""Main simulation entry point: runs data loading, faults, engine, variants, BOM & plots."""

import argparse
import json
from pathlib import Path

from src.alert_engine import fit_upstream_transfer, run_alert_engine
from src.bom_and_power import CORE_BOM, VARIANT_B_BOM, build_bom_dataframe, compute_power_budget
from src.config import OUTPUTS_DIR, PLOTS_DIR, TEST_START, TRAIN_END
from src.data_loader import compute_thresholds, load_or_fetch_data
from src.evaluate import evaluate_simulation
from src.fault_injector import inject_faults
from src.plots import (
    plot_fault_handling,
    plot_flood_events_zoom,
    plot_full_record,
    plot_lead_times_and_tilt,
    plot_system_architecture,
)
from src.variants import simulate_variant_c_pier_tilt, simulate_variant_d_offline_failsafe


def main(force_refresh: bool = False) -> dict:
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)

    df = load_or_fetch_data(force_refresh=force_refresh)
    thresholds = compute_thresholds(df)
    df_faulty, fault_meta = inject_faults(df)

    # Calibrate upstream regression strictly on training split
    transfer = fit_upstream_transfer(df.loc[:TRAIN_END], lag_steps=12)

    sim_full = run_alert_engine(df_faulty, thresholds, transfer, use_upstream_and_rate=True)
    sim_static = run_alert_engine(df_faulty, thresholds, transfer, use_upstream_and_rate=False)

    eval_train = evaluate_simulation(sim_full.loc[:TRAIN_END], thresholds, "TRAIN (2023-01 to 2024-06)")
    eval_test = evaluate_simulation(sim_full.loc[TEST_START:], thresholds, "TEST (2024-07 to 2025-12)")
    eval_full = evaluate_simulation(sim_full, thresholds, "FULL RECORD (2023-2025)")
    eval_static = evaluate_simulation(sim_static, thresholds, "STATIC BASELINE (2023-2025)")

    tilt_df, var_c_summary = simulate_variant_c_pier_tilt(df, thresholds)
    var_d_summary = simulate_variant_d_offline_failsafe(sim_full)

    core_bom_df = build_bom_dataframe(CORE_BOM)
    var_b_bom_df = build_bom_dataframe(VARIANT_B_BOM)
    power_budget = compute_power_budget()

    # Export tabular artifacts
    eval_full["crossings"].to_csv(OUTPUTS_DIR / "crossing_lead_times.csv", index=False)
    core_bom_df.to_csv(OUTPUTS_DIR / "bom_core_under_25k.csv", index=False)
    var_b_bom_df.to_csv(OUTPUTS_DIR / "bom_variant_b_under_15k.csv", index=False)
    power_budget["loads"].to_csv(OUTPUTS_DIR / "power_budget_loads.csv", index=False)

    summary = {
        "thresholds_m": {k: round(v, 3) for k, v in thresholds.items()},
        "upstream_transfer": {"slope": round(transfer[0], 4), "intercept": round(transfer[1], 4)},
        "core_bom_total_inr": int(core_bom_df["Total (INR)"].sum()),
        "variant_b_bom_total_inr": int(var_b_bom_df["Total (INR)"].sum()),
        "power_budget": {k: v for k, v in power_budget.items() if k != "loads"},
        "splits": {
            "train": {k: v for k, v in eval_train.items() if k != "crossings"},
            "test": {k: v for k, v in eval_test.items() if k != "crossings"},
            "full": {k: v for k, v in eval_full.items() if k != "crossings"},
            "static_baseline": {k: v for k, v in eval_static.items() if k != "crossings"},
        },
        "variant_c_pier_tilt": var_c_summary,
        "variant_d_offline": var_d_summary,
    }
    with open(OUTPUTS_DIR / "simulation_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, default=str)

    # Generate plots
    plot_system_architecture(PLOTS_DIR / "01_system_architecture.png")
    plot_full_record(sim_full, thresholds, TRAIN_END, PLOTS_DIR / "02_full_record_overview.png")
    plot_fault_handling(sim_full, fault_meta, thresholds, PLOTS_DIR / "03_fault_handling_zoom.png")
    plot_flood_events_zoom(sim_full, thresholds, PLOTS_DIR / "04_flood_events_zoom.png")
    plot_lead_times_and_tilt(eval_full, eval_static, tilt_df, PLOTS_DIR / "05_lead_time_and_variants.png")

    print(f"Thresholds (m): Warning={thresholds['warning_m']:.3f}, Danger={thresholds['danger_m']:.3f}, "
          f"HFL={thresholds['hfl_m']:.3f}, Deck={thresholds['deck_bottom_m']:.3f}")
    print(f"Core BOM Total: INR {summary['core_bom_total_inr']:,} | Variant B BOM Total: INR {summary['variant_b_bom_total_inr']:,}")
    print(f"Power Budget: {power_budget['design_wh_day']} Wh/day | 120 Wh battery -> {power_budget['cloudy_days_with_storm']} cloudy days + 12h storm")
    for name, sp in summary["splits"].items():
        print(f"  [{name.upper()}] crossings={sp['num_danger_crossings']}, min_lead={sp['min_lead_min']}m, "
              f"median_lead={sp['median_lead_min']}m, all_60m={sp['all_met_60min']}, "
              f"L3_false/yr={sp['false_alarms'][3]['false_per_year']}")
    print("Plots saved to:", PLOTS_DIR)
    print("Outputs saved to:", OUTPUTS_DIR)
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run Case 1 Bridge Flood Early-Warning Simulation")
    parser.add_argument("--refresh", action="store_true", help="Re-download raw UK EA & Open-Meteo data")
    args = parser.parse_args()
    main(force_refresh=args.refresh)
