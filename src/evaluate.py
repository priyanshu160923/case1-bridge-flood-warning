"""Evaluation of lead times per danger crossing, false alarms per level, and split metrics."""

import pandas as pd


def evaluate_simulation(sim: pd.DataFrame, thresholds: dict, period_name: str = "FULL") -> dict:
    """Compute crossing-by-crossing Level 3 lead times and false alarms per level."""
    danger_m = thresholds["danger_m"]
    warning_m = thresholds["warning_m"]
    years = max(1e-6, (sim.index[-1] - sim.index[0]).total_seconds() / (365.25 * 86400.0))

    # Ground-truth clean danger crossings (each crossing of clean dn_level_m >= danger_m)
    above_danger = sim["dn_level_m"] >= danger_m
    crossing_times = sim.index[above_danger & ~above_danger.shift(1, fill_value=False)]

    # Group contiguous Level 3 episodes
    l3_active = sim["alert_level"] == 3
    l3_starts = sim.index[l3_active & ~l3_active.shift(1, fill_value=False)]
    l3_ends = sim.index[l3_active & ~l3_active.shift(-1, fill_value=False)]
    l3_episodes = list(zip(l3_starts, l3_ends))

    crossing_rows = []
    matched_episodes = set()
    for idx, c_time in enumerate(crossing_times, start=1):
        # Find active or recently ended (within 3h) episode covering or preceding c_time
        lead_min = None
        fired_at = None
        ep_peak = None
        for ep_i, (s_t, e_t) in enumerate(l3_episodes):
            if s_t <= c_time <= e_t + pd.Timedelta(hours=1):
                lead_min = (c_time - s_t).total_seconds() / 60.0
                fired_at = s_t
                ep_peak = float(sim.loc[s_t:e_t + pd.Timedelta(hours=6), "dn_level_m"].max())
                matched_episodes.add(ep_i)
                break
        if lead_min is None:
            # Check if an episode started slightly after crossing (missed early lead time)
            for ep_i, (s_t, e_t) in enumerate(l3_episodes):
                if c_time < s_t <= c_time + pd.Timedelta(hours=4):
                    lead_min = (c_time - s_t).total_seconds() / 60.0
                    fired_at = s_t
                    ep_peak = float(sim.loc[c_time:e_t, "dn_level_m"].max())
                    matched_episodes.add(ep_i)
                    break

        crossing_rows.append({
            "crossing_id": idx,
            "danger_crossing_time": c_time,
            "l3_fired_time": fired_at,
            "lead_time_min": lead_min,
            "event_peak_m": ep_peak if ep_peak is not None else float(sim.loc[c_time:c_time + pd.Timedelta(hours=6), "dn_level_m"].max()),
            "met_60min_target": (lead_min is not None) and (lead_min >= 60.0),
        })

    # Count false alarms per alert level (episode-based, excluding genuine fault watches for L1)
    false_alarms = {}
    for lvl in (1, 2, 3):
        active = sim["alert_level"] >= lvl
        starts = sim.index[active & ~active.shift(1, fill_value=False)]
        ends = sim.index[active & ~active.shift(-1, fill_value=False)]
        total_eps = len(starts)
        false_eps = 0
        for s_t, e_t in zip(starts, ends):
            win = sim.loc[s_t - pd.Timedelta(hours=2):e_t + pd.Timedelta(hours=12)]
            if lvl == 3:
                is_true = (win["dn_level_m"].max() >= danger_m)
            elif lvl == 2:
                is_true = (win["dn_level_m"].max() >= 0.85 * warning_m)
            else:
                # For L1, true if river rises >= 1.50m, or upstream >= 1.60m, or a real sensor fault was active
                is_true = (
                    (win["dn_level_m"].max() >= 1.50)
                    or (win["up_level_m"].max() >= 1.60)
                    or bool(win["inj_stuck"].any())
                    or bool(win["inj_gap"].any())
                )
            if not is_true:
                false_eps += 1
        false_alarms[lvl] = {
            "total_episodes": total_eps,
            "false_episodes": false_eps,
            "false_per_year": round(false_eps / years, 2),
        }

    # Fault detection precision/recall check
    spike_recall = float((sim["fault_spike"] & sim["inj_spike"]).sum() / max(1, sim["inj_spike"].sum()))
    spike_false = int((sim["fault_spike"] & ~sim["inj_spike"]).sum())
    stuck_detected = bool((sim["fault_stuck"] & sim["inj_stuck"]).any())
    stuck_false = int((sim["fault_stuck"] & ~sim["inj_stuck"]).sum())
    gap_detected = bool((sim["fault_silent"] & sim["inj_gap"]).any())

    crossings_df = pd.DataFrame(crossing_rows)
    leads = crossings_df["lead_time_min"].dropna()
    return {
        "period": period_name,
        "years": round(years, 2),
        "num_danger_crossings": len(crossings_df),
        "crossings": crossings_df,
        "min_lead_min": float(leads.min()) if len(leads) else None,
        "median_lead_min": float(leads.median()) if len(leads) else None,
        "all_met_60min": bool(crossings_df["met_60min_target"].all()) if len(crossings_df) else True,
        "false_alarms": false_alarms,
        "fault_metrics": {
            "spike_recall": spike_recall,
            "spike_false_flags": spike_false,
            "stuck_detected": stuck_detected,
            "stuck_false_flags": stuck_false,
            "gap_detected": gap_detected,
        },
    }
