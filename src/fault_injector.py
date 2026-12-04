"""Deterministic field-fault injector for bridge ultrasonic sensor stream."""

import numpy as np
import pandas as pd

from .config import (
    FLOOD_GAP_START,
    FLOOD_GAP_STEPS,
    NUM_DEBRIS_SPIKES,
    RANDOM_SEED,
    STUCK_DURATION_STEPS,
    STUCK_WINDOW_START,
)


def inject_faults(df: pd.DataFrame, seed: int = RANDOM_SEED) -> tuple[pd.DataFrame, dict]:
    """Inject debris spikes, a 12-hour stuck window, and a 6-hour flood-time gap.

    Returns the dataframe with ``dn_raw_m`` and ground-truth fault boolean columns,
    plus a summary dictionary of injected fault locations.
    """
    rng = np.random.default_rng(seed)
    out = df.copy()
    out["dn_raw_m"] = out["dn_level_m"].copy()
    out["inj_spike"] = False
    out["inj_stuck"] = False
    out["inj_gap"] = False

    # 1. Inject 12-hour stuck sensor period (constant value for 48 consecutive steps)
    stuck_start = pd.Timestamp(STUCK_WINDOW_START)
    stuck_idx = pd.date_range(stuck_start, periods=STUCK_DURATION_STEPS, freq="15min")
    stuck_val = float(out.loc[stuck_start, "dn_level_m"])
    out.loc[stuck_idx, "dn_raw_m"] = stuck_val
    out.loc[stuck_idx, "inj_stuck"] = True

    # 2. Inject 6-hour missing-data gap during a real flood event (24 NaN readings)
    gap_start = pd.Timestamp(FLOOD_GAP_START)
    gap_idx = pd.date_range(gap_start, periods=FLOOD_GAP_STEPS, freq="15min")
    out.loc[gap_idx, "dn_raw_m"] = np.nan
    out.loc[gap_idx, "inj_gap"] = True

    # 3. Inject >= 20 single-reading debris spikes (avoiding stuck/gap/boundary windows)
    forbidden = out["inj_stuck"] | out["inj_gap"]
    # Expand forbidden buffer by 2 steps so spikes remain isolated single-step anomalies
    forbidden_buf = forbidden | forbidden.shift(1, fill_value=False) | forbidden.shift(-1, fill_value=False)
    valid_pos = np.where(~forbidden_buf.values & (np.arange(len(out)) > 10) & (np.arange(len(out)) < len(out) - 10))[0]

    # Pick stratified candidates: 18 random base/moderate days + 7 elevated/near-warning days
    elevated_pos = valid_pos[out["dn_level_m"].iloc[valid_pos].values > 1.5]
    normal_pos = valid_pos[out["dn_level_m"].iloc[valid_pos].values <= 1.5]

    chosen = []
    for pool, count in [(elevated_pos, 7), (normal_pos, NUM_DEBRIS_SPIKES - 7)]:
        perm = rng.permutation(pool)
        for p in perm:
            if all(abs(int(p) - int(c)) >= 8 for c in chosen):
                chosen.append(int(p))
            if len([c for c in chosen]) >= (7 if pool is elevated_pos else NUM_DEBRIS_SPIKES):
                break

    spike_records = []
    for p in chosen:
        mag = float(rng.uniform(1.25, 2.85))
        ts = out.index[p]
        out.iloc[p, out.columns.get_loc("dn_raw_m")] += mag
        out.iloc[p, out.columns.get_loc("inj_spike")] = True
        spike_records.append({"timestamp": ts, "clean_m": float(out.iloc[p]["dn_level_m"]), "spike_m": float(out.iloc[p]["dn_raw_m"])})

    meta = {
        "seed": seed,
        "num_spikes": len(spike_records),
        "spike_timestamps": [r["timestamp"] for r in spike_records],
        "stuck_start": stuck_start,
        "stuck_end": stuck_idx[-1],
        "stuck_value_m": stuck_val,
        "gap_start": gap_start,
        "gap_end": gap_idx[-1],
    }
    return out, meta
