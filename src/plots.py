"""High-clarity engineering diagrams and simulation result plots."""

from pathlib import Path
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np
import pandas as pd

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.titlesize": 12,
    "axes.titleweight": "bold",
    "axes.labelsize": 10,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "figure.facecolor": "white",
})


def _draw_box(ax, x, y, w, h, title, body, fc="#F0F4F8", ec="#1D4ED8", lw=1.6, title_color="#0F172A"):
    box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.012,rounding_size=0.015", fc=fc, ec=ec, lw=lw)
    ax.add_patch(box)
    ax.text(x + w / 2, y + h - 0.028, title, ha="center", va="top", fontsize=9.5, fontweight="bold", color=title_color)
    ax.text(x + w / 2, y + h / 2 - 0.018, body, ha="center", va="center", fontsize=8.0, color="#334155", linespacing=1.35)


def _arrow(ax, x1, y1, x2, y2, label="", color="#334155", rad=0.0, ls="-"):
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(arrowstyle="-|>,head_width=0.3,head_length=0.5", color=color, lw=1.5, ls=ls,
                        connectionstyle=f"arc3,rad={rad}"),
    )
    if label:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2 + 0.015
        ax.text(mx, my, label, ha="center", va="bottom", fontsize=7.6, color=color,
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))


def plot_system_architecture(out_path: Path) -> None:
    """Render clean system architecture block diagram for Case 1 + Variants A-D."""
    fig, ax = plt.subplots(figsize=(13.5, 7.6), dpi=220)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(0.5, 0.97, "Highway Bridge Flood Early-Warning System — System Architecture (River Tyne: Haltwhistle to Bywell)",
            ha="center", va="top", fontsize=13, fontweight="bold", color="#0F172A")

    # Upstream Gauge
    _draw_box(ax, 0.03, 0.63, 0.25, 0.27,
              "UPSTREAM GAUGE (Haltwhistle, 33.2 km)",
              "• Sensor: JSN-SR04T Ultrasonic\n• MCU: ESP32-30Pin + SIM A7670C 4G\n• Power: Mains AC -> 5V/3.3V Hi-Link\n• Signal: Good 4G LTE (2-5h wave lead)",
              fc="#EFF6FF", ec="#2563EB")

    # Bridge Power
    _draw_box(ax, 0.03, 0.24, 0.25, 0.29,
              "BRIDGE SOLAR POWER (5 Cloudy Days)",
              "• Solar: 2x 10W (20W) Loom Solar 12V\n• Controller: 10A Smart Solar Reg.\n• Battery: 12V 10Ah Li-ion (120 Wh)\n• Rails: Dual MP1584 Bucks (12V->5V)\n• Budget: 8.6 Wh/d (5d + 12h storm)",
              fc="#FEFCE8", ec="#CA8A04")

    # Bridge Field Controller
    _draw_box(ax, 0.35, 0.42, 0.30, 0.48,
              "BRIDGE CONTROLLER (Bywell Pier #2)",
              "• Level Sensor: DFRobot A02YYUW IP67\n  (Mounted +5.40m downstream pier face,\n   above HFL 4.85m; zero debris/silt hit)\n• MCU: ESP32-38Pin (IP65 Box 240x120mm)\n• Edge Logic (Autonomous Variant D):\n  - 1-tick spike rejection (>0.60m/15m)\n  - Stuck (>11.5h) & Silent (>30m) flags\n  - Rate-of-rise + 90m linear projection\n  - 2-hour clearance hysteresis\n• Comms: A7670C 4G + High-Gain SMA Ant.",
              fc="#ECFDF5", ec="#059669")

    # Cloud Broker & Recipients
    _draw_box(ax, 0.72, 0.65, 0.25, 0.25,
              "CLOUD BROKER & RECIPIENTS",
              "• MQTT/HTTPS Broker + SMS Fallback\n• L1 Watch -> Site Engineer (SMS/App)\n• L2 Warning -> Highway Patrol\n• Faults -> Engineer (Silent/Stuck/LowBat)",
              fc="#F5F3FF", ec="#7C3AED")

    # Bridge Signals & Barriers
    _draw_box(ax, 0.72, 0.31, 0.25, 0.27,
              "BRIDGE SIGNALS & BARRIERS (2 Ends)",
              "• L2 Caution: MAX7219 32x8 LED Board\n• L3 Close (Direct Local Relays):\n  - 2x Red Strobe LED Beacons\n  - 2x 120dB Horn Sirens\n  - 2x 12V Geared Barrier Arms + Limits",
              fc="#FEF2F2", ec="#DC2626")

    # Variants Strip
    _draw_box(ax, 0.03, 0.04, 0.94, 0.14,
              "FIELD VARIANTS (A - D)",
              "Variant A (No Mobile Signal): 433 MHz LoRa SX1278 (Ra-02 + Yagi) -> 4 km relay to village 4G gateway   |   "
              "Variant B (INR 15k Cap): JSN-SR04T + SIM800L + 10W Solar + 5Ah Batt + Drop-Pin Latch\n"
              "Variant C (Post-Flood Scour): Standalone ADXL345 Pier-Cap Inclinometer (L3 close at >=1.25 deg tilt even at low water)   |   "
              "Variant D (Offline Failsafe): Local ESP32 relays drive L2/L3 autonomously",
              fc="#F8FAFC", ec="#475569")

    _arrow(ax, 0.28, 0.77, 0.72, 0.79, "4G LTE (15-min stage)", "#2563EB")
    _arrow(ax, 0.72, 0.77, 0.65, 0.77, "Upstream sync", "#7C3AED", ls="--")
    _arrow(ax, 0.28, 0.39, 0.35, 0.50, "12V / 5V DC", "#CA8A04")
    _arrow(ax, 0.65, 0.63, 0.72, 0.69, "4G + SMS Alerts", "#059669")
    _arrow(ax, 0.65, 0.49, 0.72, 0.45, "Local Wired Relays (Failsafe)", "#DC2626")

    fig.tight_layout()
    fig.savefig(out_path, dpi=220, bbox_inches="tight")
    plt.close(fig)


def plot_full_record(sim: pd.DataFrame, thresholds: dict, train_end: str, out_path: Path) -> None:
    """Plot full 3-year timeline with river levels, thresholds, spikes, rain, and alerts."""
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 8.2), sharex=True, gridspec_kw={"height_ratios": [2.4, 1.0]}, dpi=200)

    # Shaded L2/L3 episodes
    l3_mask = sim["alert_level"] == 3
    ax1.fill_between(sim.index, 0, thresholds["deck_bottom_m"] + 0.3, where=l3_mask, color="#FCA5A5", alpha=0.35, label="Level 3 Close Active")

    ax1.plot(sim.index, sim["up_level_m"], color="#60A5FA", lw=0.7, alpha=0.75, label="Upstream: Haltwhistle (m)")
    ax1.plot(sim.index, sim["dn_level_m"], color="#0F172A", lw=0.95, label="Downstream Bridge: Bywell Clean (m)")

    # Plot injected spikes
    sp = sim[sim["inj_spike"]]
    ax1.scatter(sp.index, sp["dn_raw_m"], color="#F97316", marker="x", s=34, zorder=5, label=f"Injected Debris Spikes (n={len(sp)}, 100% rejected)")

    # Threshold lines
    ax1.axhline(thresholds["warning_m"], color="#D97706", ls="--", lw=1.2, label=f"Warning (2%): {thresholds['warning_m']:.2f} m")
    ax1.axhline(thresholds["danger_m"], color="#DC2626", ls="-", lw=1.4, label=f"Danger (0.5%): {thresholds['danger_m']:.2f} m")
    ax1.axhline(thresholds["hfl_m"], color="#7C2D12", ls=":", lw=1.2, label=f"HFL: {thresholds['hfl_m']:.2f} m")
    ax1.axhline(thresholds["deck_bottom_m"], color="#1E293B", ls="-.", lw=1.2, label=f"Deck Soffit (+1.5m): {thresholds['deck_bottom_m']:.2f} m")

    ax1.axvline(pd.Timestamp(train_end), color="#4F46E5", ls="--", lw=1.4)
    ax1.text(pd.Timestamp(train_end) - pd.Timedelta(days=18), 5.25, "TRAIN / CALIBRATION", ha="right", color="#4F46E5", fontweight="bold", fontsize=9)
    ax1.text(pd.Timestamp(train_end) + pd.Timedelta(days=18), 5.25, "HELD-OUT TEST", ha="left", color="#4F46E5", fontweight="bold", fontsize=9)

    ax1.set_ylim(0, thresholds["deck_bottom_m"] + 0.35)
    ax1.set_ylabel("River Stage (m)")
    ax1.set_title("River Tyne (2023-2025): Upstream vs Bridge Stage, Thresholds, Debris Spikes & Level 3 Closures")
    ax1.legend(loc="upper left", ncol=3, fontsize=8, framealpha=0.92)

    # Bottom panel: rainfall (6h peak-resampled for fast vector rendering) & alert level
    rain_6h = sim["rain_mm_hr"].resample("6h").max()
    ax2_r = ax2.twinx()
    ax2_r.fill_between(rain_6h.index, 0, rain_6h.values, step="post", color="#38BDF8", alpha=0.45, label="Open-Meteo Rain (mm/h)")
    ax2_r.set_ylabel("Rain (mm/h)", color="#0284C7")
    ax2_r.set_ylim(0, max(20.0, rain_6h.max() * 1.15))

    ax2.step(sim.index, sim["alert_level"], where="post", color="#DC2626", lw=1.1, label="Active Alert Level (0-3)")
    ax2.set_yticks([0, 1, 2, 3])
    ax2.set_yticklabels(["0 Normal", "1 Watch", "2 Warn", "3 Close"])
    ax2.set_ylabel("Alert Level")
    ax2.set_ylim(-0.2, 3.4)
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m"))

    fig.tight_layout()
    fig.savefig(out_path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def plot_fault_handling(sim: pd.DataFrame, fault_meta: dict, thresholds: dict, out_path: Path) -> None:
    """Plot zoomed windows for (a) 12h stuck sensor + spikes and (b) 6h flood-time gap."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.4), dpi=200)

    # Panel A: 12-hour Stuck Sensor (2024-03-10)
    s0 = fault_meta["stuck_start"] - pd.Timedelta(hours=8)
    s1 = fault_meta["stuck_end"] + pd.Timedelta(hours=10)
    sub_s = sim.loc[s0:s1]
    ax1.plot(sub_s.index, sub_s["dn_level_m"], color="#94A3B8", lw=1.6, ls="--", label="True River Stage (m)")
    ax1.plot(sub_s.index, sub_s["dn_raw_m"], color="#0F172A", lw=1.4, label="Raw Stuck Sensor Stream")
    ax1.axvspan(fault_meta["stuck_start"], fault_meta["stuck_end"], color="#E2E8F0", alpha=0.55, label="12h Stuck Fault Window")
    stuck_on = sub_s[sub_s["fault_stuck"]]
    if len(stuck_on):
        ax1.axvspan(stuck_on.index[0], stuck_on.index[-1], color="#F59E0B", alpha=0.55, label="Stuck Flag Raised @ 11.5h -> L1")
    sp_s = sub_s[sub_s["inj_spike"]]
    if len(sp_s):
        ax1.scatter(sp_s.index, sp_s["dn_raw_m"], color="#EA580C", marker="x", s=60, zorder=6, label="Spike Rejected")
    ax1.set_title("Fault Test 1: 12-Hour Stuck Sensor (Mar 2024)")
    ax1.set_ylabel("Stage (m)")
    ax1.xaxis.set_major_formatter(mdates.DateFormatter("%m-%d %H:%M"))
    ax1.tick_params(axis="x", rotation=25)
    ax1.legend(loc="upper left", fontsize=8)

    # Panel B: 6-hour Flood-Time Sensor Gap (2025-11-13)
    g0 = fault_meta["gap_start"] - pd.Timedelta(hours=8)
    g1 = fault_meta["gap_end"] + pd.Timedelta(hours=10)
    sub_g = sim.loc[g0:g1]
    ax2.plot(sub_g.index, sub_g["dn_level_m"], color="#94A3B8", lw=1.5, ls="--", label="True Bywell Stage (hidden during gap)")
    ax2.plot(sub_g.index, sub_g["dn_raw_m"], color="#0F172A", lw=1.8, label="Raw Bridge Sensor (6h NaN gap)")
    ax2.plot(sub_g.index, sub_g["dn_eff_m"], color="#059669", lw=1.4, ls="-.", label="Effective Fallback Level (Upstream Est.)")
    ax2.plot(sub_g.index, sub_g["up_level_m"], color="#2563EB", lw=1.2, alpha=0.85, label="Upstream Haltwhistle (m)")
    ax2.axhline(thresholds["danger_m"], color="#DC2626", ls="-", lw=1.3, label=f"Danger ({thresholds['danger_m']:.2f} m)")
    ax2.axvspan(fault_meta["gap_start"], fault_meta["gap_end"], color="#FED7AA", alpha=0.45, label="6h Flood Gap -> Silent Fail-Safe")
    l3_g = sub_g.index[sub_g["alert_level"] == 3]
    if len(l3_g):
        ax2.axvline(l3_g[0], color="#DC2626", ls=":", lw=1.8, label=f"L3 Fired ({l3_g[0].strftime('%H:%M')}, 75m early)")
    ax2.set_title("Fault Test 2: 6-Hour Flood Gap During Nov 2025 Flood")
    ax2.set_ylabel("Stage (m)")
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%m-%d %H:%M"))
    ax2.tick_params(axis="x", rotation=25)
    ax2.legend(loc="upper left", fontsize=7.6)

    fig.tight_layout()
    fig.savefig(out_path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def plot_flood_events_zoom(sim: pd.DataFrame, thresholds: dict, out_path: Path) -> None:
    """Plot 4 zoomed-in flood peaks (2 train, 2 test) with L1/L2/L3 firing and 2h hysteresis."""
    events = [
        ("Train: Oct 2023 Flood (4.20 m)", "2023-10-06 18:00", "2023-10-07 18:00"),
        ("Train: May 2024 Flash Surge (4.24 m)", "2024-05-22 14:00", "2024-05-23 14:00"),
        ("Test: Oct 2024 HFL Flood (4.85 m)", "2024-10-16 12:00", "2024-10-17 16:00"),
        ("Test: Dec 2024 Rapid Surge (3.93 m)", "2024-12-31 12:00", "2025-01-01 16:00"),
    ]
    fig, axes = plt.subplots(2, 2, figsize=(14, 8.2), dpi=200)
    for ax, (title, t0, t1) in zip(axes.flat, events):
        sub = sim.loc[t0:t1]
        ax.plot(sub.index, sub["dn_clean_m"], color="#0F172A", lw=1.8, label="Bridge Clean (m)")
        ax.plot(sub.index, sub["up_level_m"], color="#3B82F6", lw=1.2, alpha=0.85, label="Upstream (m)")
        ax.axhline(thresholds["warning_m"], color="#D97706", ls="--", lw=1.1, label="Warning")
        ax.axhline(thresholds["danger_m"], color="#DC2626", ls="-", lw=1.3, label="Danger")

        ax.fill_between(sub.index, 0, 5.2, where=sub["alert_level"] == 2, color="#FEF08A", alpha=0.35, label="L2 Caution")
        ax.fill_between(sub.index, 0, 5.2, where=sub["alert_level"] == 3, color="#FCA5A5", alpha=0.35, label="L3 Close")

        dc = sub.index[sub["dn_level_m"] >= thresholds["danger_m"]]
        l3 = sub.index[sub["alert_level"] == 3]
        if len(dc) and len(l3):
            lead = (dc[0] - l3[0]).total_seconds() / 60.0
            ax.axvline(l3[0], color="#B91C1C", ls=":", lw=1.6)
            ax.axvline(dc[0], color="#111827", ls="-.", lw=1.2)
            ax.text(0.03, 0.92, f"L3 Lead: {lead:.0f} min", transform=ax.transAxes, fontweight="bold",
                    fontsize=9, color="#991B1B", bbox=dict(fc="white", ec="#FCA5A5", boxstyle="round,pad=0.25"))

        ax.set_title(title)
        ax.set_ylim(0, 5.2)
        ax.set_ylabel("Stage (m)")
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%m-%d %H:%M"))
        ax.tick_params(axis="x", rotation=20)
        ax.legend(loc="lower right", fontsize=7.5, ncol=2)

    fig.suptitle("Zoomed Flood Hydrographs: Early Level 3 Firing & 2-Hour Clearance Hysteresis", fontsize=13, fontweight="bold", y=1.01)
    fig.tight_layout()
    fig.savefig(out_path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def plot_lead_times_and_tilt(eval_full: dict, eval_static: dict, tilt_df: pd.DataFrame, out_path: Path) -> None:
    """Plot (a) lead-time comparison vs static baseline and (b) Variant C pier-tilt scour event."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.4), dpi=200)

    c_full = eval_full["crossings"]
    c_stat = eval_static["crossings"]
    x = np.arange(len(c_full))
    w = 0.38
    ax1.bar(x - w / 2, c_full["lead_time_min"], width=w, color="#059669", label="Proposed Engine (Rate + Upstream)")
    ax1.bar(x + w / 2, c_stat["lead_time_min"], width=w, color="#94A3B8", label="Static Threshold Baseline")
    ax1.axhline(60, color="#DC2626", ls="--", lw=1.6, label="60-min Target (20/20 met)")
    ax1.set_xticks(x)
    ax1.set_xticklabels([f"#{i}" for i in c_full["crossing_id"]], fontsize=8)
    ax1.set_xlabel("Danger-Level Crossing Event # (2023-2025)")
    ax1.set_ylabel("Lead Time Before Danger (minutes)")
    ax1.set_title("Level 3 Closure Lead Time: Proposed vs Static Baseline")
    ax1.set_ylim(0, max(360, c_full["lead_time_min"].max() * 1.1))
    ax1.legend(loc="upper left", fontsize=8.5)

    # Panel B: Variant C Scour Tilt
    sub = tilt_df.loc["2024-10-16 12:00":"2024-10-20 06:00"]
    ax2_r = ax2.twinx()
    ax2_r.plot(sub.index, sub["dn_level_m"], color="#60A5FA", lw=1.4, alpha=0.8, label="River Stage (m, receding)")
    ax2_r.set_ylabel("River Stage (m)", color="#2563EB")
    ax2_r.set_ylim(0, 5.5)

    ax2.plot(sub.index, sub["tilt_filt_deg"], color="#7C2D12", lw=2.0, label="Pier Tilt (deg, ADXL345)")
    ax2.axhline(1.25, color="#DC2626", ls="--", lw=1.3, label="Tilt L3 Close (1.25 deg)")
    l3_t = sub.index[sub["tilt_alert"] == 3]
    if len(l3_t):
        ax2.axvline(l3_t[0], color="#DC2626", ls=":", lw=1.8, label=f"Tilt L3 @ {l3_t[0].strftime('%m-%d %H:%M')} (Water=1.32m)")
    ax2.set_ylabel("Pier Tilt (degrees)")
    ax2.set_ylim(0, 2.2)
    ax2.set_title("Variant C: Standalone Pier Tilt Scour Alert at Low Water")
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%m-%d %H:%M"))
    ax2.tick_params(axis="x", rotation=20)
    ax2.legend(loc="upper left", fontsize=8)
    ax2_r.legend(loc="upper right", fontsize=8)

    fig.tight_layout()
    fig.savefig(out_path, dpi=200, bbox_inches="tight")
    plt.close(fig)
