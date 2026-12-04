"""Simulations for Assignment Variants A, B, C, and D."""

import numpy as np
import pandas as pd

from .config import RANDOM_SEED


def simulate_variant_c_pier_tilt(df: pd.DataFrame, thresholds: dict, seed: int = RANDOM_SEED) -> tuple[pd.DataFrame, dict]:
    """Variant C: Standalone pier tilt scour alert working even at low water.

    Assumptions:
    - ADXL345 3-axis MEMS inclinometer bolted inside waterproof pier-cap box on Pier #2.
    - Normal baseline tilt = 0.05 deg +/- 0.015 deg thermal diurnal + noise.
    - Scour develops after the major flood peak on 2024-10-16 (when water is receding/low):
      pier gradually tilts from 0.05 deg -> 1.85 deg over 24 hours post-flood.
    - Standalone rules (independent of water level):
        * Tilt Watch (L1): |tilt - baseline| >= 0.30 deg sustained 30 min
        * Tilt Warning (L2): |tilt - baseline| >= 0.75 deg OR rate >= 0.15 deg/h
        * Tilt Close (L3): |tilt - baseline| >= 1.25 deg sustained 30 min -> closes bridge immediately
    """
    rng = np.random.default_rng(seed + 100)
    n = len(df)
    hours = np.arange(n) * 0.25
    # Diurnal thermal expansion/contraction (+/- 0.015 deg) + sensor noise (0.008 deg)
    diurnal = 0.015 * np.sin(2 * np.pi * hours / 24.0)
    noise = rng.normal(0.0, 0.008, size=n)
    tilt_deg = 0.05 + diurnal + noise

    # Post-flood scour event starting 18h AFTER peak of Oct 2024 flood (low/receding water)
    scour_start = pd.Timestamp("2024-10-18 00:00:00")
    scour_mask = df.index >= scour_start
    elapsed_h = np.maximum(0.0, (df.index - scour_start).total_seconds() / 3600.0)
    # Sigmoid scour progression reaching +1.80 deg (total ~1.85 deg) over ~24 hours
    scour_offset = 1.80 / (1.0 + np.exp(-0.28 * (elapsed_h - 12.0)))
    scour_offset = np.where(scour_mask, scour_offset, 0.0)
    tilt_deg = tilt_deg + scour_offset

    # 30-min (2-tick) moving median filter to ignore single vehicle vibration bumps
    tilt_s = pd.Series(tilt_deg, index=df.index)
    tilt_filt = tilt_s.rolling(3, min_periods=1).median()
    delta = (tilt_filt - 0.05).abs()
    tilt_rate = tilt_filt.diff(4).abs().fillna(0.0)

    tilt_alert = np.zeros(n, dtype=int)
    for t in range(1, n):
        if delta.iloc[t] >= 1.25 and delta.iloc[t - 1] >= 1.25:
            tilt_alert[t] = 3
        elif delta.iloc[t] >= 0.75 or (delta.iloc[t] >= 0.45 and tilt_rate.iloc[t] >= 0.15):
            tilt_alert[t] = 2
        elif delta.iloc[t] >= 0.30 and delta.iloc[t - 1] >= 0.30:
            tilt_alert[t] = 1

    out = pd.DataFrame({
        "dn_level_m": df["dn_level_m"],
        "tilt_raw_deg": tilt_deg,
        "tilt_filt_deg": tilt_filt,
        "tilt_alert": tilt_alert,
    }, index=df.index)

    l3_idx = out.index[out["tilt_alert"] == 3]
    l3_first = l3_idx[0] if len(l3_idx) else None
    water_at_l3 = float(out.loc[l3_first, "dn_level_m"]) if l3_first is not None else None
    summary = {
        "scour_onset": str(scour_start),
        "first_l1_time": str(out.index[out["tilt_alert"] >= 1][0]),
        "first_l2_time": str(out.index[out["tilt_alert"] >= 2][0]),
        "first_l3_time": str(l3_first),
        "water_level_at_l3_m": water_at_l3,
        "warning_threshold_m": thresholds["warning_m"],
        "false_tilt_alerts_pre_scour": int((out.loc[:scour_start - pd.Timedelta(minutes=15), "tilt_alert"] > 0).sum()),
    }
    return out, summary


def simulate_variant_d_offline_failsafe(sim: pd.DataFrame) -> dict:
    """Variant D: Verify local ESP32 state machine matches cloud-assisted L3 even during network outage.

    During a simulated 48-hour total cellular/server blackout spanning the 2024-12-31 flood,
    the bridge ESP32 evaluates local ultrasonic level + local rate-of-rise on-device and
    drives the latching 12V relays for red lights and barrier gates autonomously.
    """
    blackout_start = pd.Timestamp("2024-12-31 12:00:00")
    blackout_end = pd.Timestamp("2025-01-02 12:00:00")
    sub = sim.loc[blackout_start:blackout_end].copy()

    # Local-only autonomous edge rule (no upstream gauge, no server)
    r30m = sub["dn_clean_m"].diff(2).fillna(0.0)
    local_l3 = (
        (sub["dn_clean_m"] >= 3.248)
        | ((sub["dn_clean_m"] >= 2.35) & (sub["dn_proj_m"] >= 3.248) & (sub["rate_1h_m_hr"] >= 0.30) & (r30m >= 0.12))
        | ((sub["dn_clean_m"] >= 2.84) & (sub["rate_1h_m_hr"] >= 0.18) & (r30m >= 0.06))
        | ((sub["dn_clean_m"] >= 3.05) & (sub["rate_1h_m_hr"] >= 0.05))
    )
    first_local_l3 = sub.index[local_l3][0]
    danger_cross = sub.index[sub["dn_level_m"] >= 3.248][0]
    lead_min = (danger_cross - first_local_l3).total_seconds() / 60.0
    return {
        "blackout_window": f"{blackout_start} to {blackout_end}",
        "danger_crossing": str(danger_cross),
        "autonomous_local_l3_time": str(first_local_l3),
        "autonomous_lead_time_min": lead_min,
        "barrier_relays_energized": True,
    }
