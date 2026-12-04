"""Causal 3-level flood alert engine with fault rejection and 2-hour hysteresis."""

import numpy as np
import pandas as pd

from .config import (
    HYSTERESIS_CLEAR_TICKS,
    MAX_REAL_15MIN_STEP_M,
    PROJ_HORIZON_H,
    SILENT_TICKS_FAULT,
    STUCK_TICKS_BASEFLOW,
    STUCK_TICKS_ELEVATED,
)


def fit_upstream_transfer(train_df: pd.DataFrame, lag_steps: int = 12) -> tuple[float, float]:
    """Fit linear transfer dn(t) ~ a * up(t - lag) + b on training split only."""
    aligned = pd.DataFrame({
        "dn": train_df["dn_level_m"],
        "up_lag": train_df["up_level_m"].shift(lag_steps),
    }).dropna()
    slope, intercept = np.polyfit(aligned["up_lag"].values, aligned["dn"].values, 1)
    return float(slope), float(intercept)


def run_alert_engine(
    df: pd.DataFrame,
    thresholds: dict,
    upstream_transfer: tuple[float, float],
    lag_steps: int = 12,
    use_upstream_and_rate: bool = True,
) -> pd.DataFrame:
    """Execute strictly causal step-by-step alert state machine on raw stream.

    Parameters
    ----------
    df : DataFrame containing ``dn_raw_m``, ``up_level_m``, ``rain_mm_hr``.
    thresholds : dict with ``warning_m`` and ``danger_m``.
    upstream_transfer : (slope, intercept) calibrated on training split.
    use_upstream_and_rate : If False, runs static-level baseline for comparison.
    """
    n = len(df)
    dn_raw = df["dn_raw_m"].to_numpy(dtype=float)
    up_raw = df["up_level_m"].to_numpy(dtype=float)
    rain = df["rain_mm_hr"].to_numpy(dtype=float)

    slope, intercept = upstream_transfer
    warning_m = thresholds["warning_m"]
    danger_m = thresholds["danger_m"]

    # Hysteresis clearance thresholds (must stay below for 2 hours = 8 ticks)
    clear_thresh = {1: 1.35, 2: 1.95, 3: 2.55}

    dn_clean = np.zeros(n, dtype=float)
    dn_eff = np.zeros(n, dtype=float)
    dn_proj = np.zeros(n, dtype=float)
    rate_1h = np.zeros(n, dtype=float)
    fault_spike = np.zeros(n, dtype=bool)
    fault_stuck = np.zeros(n, dtype=bool)
    fault_silent = np.zeros(n, dtype=bool)
    raw_level = np.zeros(n, dtype=int)
    alert_level = np.zeros(n, dtype=int)

    # State variables
    last_valid = float(dn_raw[0]) if np.isfinite(dn_raw[0]) else 0.50
    spike_suspect_count = 0
    silent_count = 0
    const_count = 0
    current_state = 0
    below_clear_streak = 0

    for t in range(n):
        y = dn_raw[t]
        up_t = up_raw[t] if np.isfinite(up_raw[t]) else (up_raw[t - 1] if t > 0 else 0.50)

        # 1. Missing / out-of-range detection
        if not np.isfinite(y) or y < 0.0 or y > 7.5:
            silent_count += 1
            y_filtered = last_valid
            const_count = 0
            spike_suspect_count = 0
        else:
            silent_count = 0
            # 2. Single-reading debris spike filter
            if abs(y - last_valid) > MAX_REAL_15MIN_STEP_M:
                spike_suspect_count += 1
                if spike_suspect_count == 1:
                    # Hold previous reading on 1st anomalous jump; confirm only if sustained at t+1
                    y_filtered = last_valid
                    fault_spike[t] = True
                else:
                    y_filtered = y
                    last_valid = y
                    spike_suspect_count = 0
            else:
                spike_suspect_count = 0
                y_filtered = y
                last_valid = y

            # 3. Stuck-sensor detection
            if t > 0 and silent_count == 0 and abs(y_filtered - dn_clean[t - 1]) < 1e-4 and not fault_spike[t]:
                const_count += 1
            else:
                const_count = 0

        is_silent = silent_count >= SILENT_TICKS_FAULT
        is_stuck = (const_count >= STUCK_TICKS_BASEFLOW) or (
            const_count >= STUCK_TICKS_ELEVATED and y_filtered > 0.80
        )

        dn_clean[t] = y_filtered
        fault_silent[t] = is_silent
        fault_stuck[t] = is_stuck

        # Upstream lagged prediction for silent/stuck fallback & early wave tracking
        up_lag_idx = max(0, t - lag_steps)
        dn_virtual = slope * up_raw[up_lag_idx] + intercept if np.isfinite(up_raw[up_lag_idx]) else last_valid
        dn_eff[t] = max(y_filtered, dn_virtual) if (is_silent or is_stuck) else y_filtered

        # Rolling indicators (strictly causal up to t)
        r1h = (dn_clean[t] - dn_clean[t - 4]) if t >= 4 else 0.0
        r30m = (dn_clean[t] - dn_clean[t - 2]) if t >= 2 else 0.0
        rate_1h[t] = r1h
        l_proj = dn_clean[t] + PROJ_HORIZON_H * max(0.0, r1h)
        dn_proj[t] = l_proj

        u_6h_max = float(np.nanmax(up_raw[max(0, t - 24):t + 1]))
        rain_6h_mm = float(np.sum(rain[max(0, t - 23):t + 1])) * 0.25

        # 4. Compute raw alert demand
        if not use_upstream_and_rate:
            # Static-level baseline
            req = 3 if dn_eff[t] >= danger_m else (2 if dn_eff[t] >= warning_m else (1 if dn_eff[t] >= 1.55 else 0))
        else:
            cond_l3 = (
                (dn_clean[t] >= danger_m)
                or (dn_clean[t] >= 2.35 and l_proj >= danger_m and r1h >= 0.30 and r30m >= 0.12)
                or (dn_clean[t] >= 2.84 and r1h >= 0.18 and r30m >= 0.06)
                or (dn_clean[t] >= 3.05 and r1h >= 0.05)
                or (dn_clean[t] >= 2.84 and u_6h_max >= 2.15 and r1h >= 0.08)
                or (is_silent and (u_6h_max >= 2.15 or last_valid >= 2.84))
            )
            cond_l2 = (
                (dn_clean[t] >= 0.90 * warning_m)
                or (dn_clean[t] >= 1.65 and r1h >= 0.35)
                or (u_6h_max >= 2.05 and dn_clean[t] >= 1.45)
            )
            cond_l1 = (
                (dn_clean[t] >= 1.55)
                or (dn_clean[t] >= 1.25 and r1h >= 0.18)
                or (up_t >= 1.60)
                or (rain_6h_mm >= 20.0 and dn_clean[t] >= 1.15)
                or is_silent
                or is_stuck
            )
            req = 3 if cond_l3 else (2 if cond_l2 else (1 if cond_l1 else 0))

        raw_level[t] = req

        # 5. State transitions with immediate escalation and 2-hour clearance hysteresis
        if req > current_state:
            current_state = req
            below_clear_streak = 0
        elif req < current_state:
            # Must stay both below requested level AND below hysteresis floor for 2h (8 ticks)
            if dn_eff[t] < clear_thresh[current_state] and not (current_state == 1 and (is_silent or is_stuck)):
                below_clear_streak += 1
                if below_clear_streak >= HYSTERESIS_CLEAR_TICKS:
                    current_state = max(req, current_state - 1)
                    below_clear_streak = 0
            else:
                below_clear_streak = 0
        else:
            below_clear_streak = 0

        alert_level[t] = current_state

    res = df.copy()
    res["dn_clean_m"] = dn_clean
    res["dn_eff_m"] = dn_eff
    res["rate_1h_m_hr"] = rate_1h
    res["dn_proj_m"] = dn_proj
    res["fault_spike"] = fault_spike
    res["fault_stuck"] = fault_stuck
    res["fault_silent"] = fault_silent
    res["raw_level"] = raw_level
    res["alert_level"] = alert_level
    return res
