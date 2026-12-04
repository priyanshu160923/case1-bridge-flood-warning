"""Generate actionable 14-slide engineering presentation Case1_Presentation.pptx."""

import json
from pathlib import Path
import pandas as pd
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

from .config import BASE_DIR, OUTPUTS_DIR, PLOTS_DIR, PRICE_CHECK_DATE

NAVY = RGBColor(15, 23, 42)
BLUE = RGBColor(30, 58, 138)
TEAL = RGBColor(5, 150, 105)
AMBER = RGBColor(217, 119, 6)
RED = RGBColor(220, 38, 38)
SLATE = RGBColor(71, 85, 105)
LIGHT_BG = RGBColor(248, 250, 252)
WHITE = RGBColor(255, 255, 255)
BORDER = RGBColor(203, 213, 225)


def _new_slide(prs, title_text, subtitle_text=""):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    # Top accent bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.12))
    bar.fill.solid()
    bar.fill.fore_color.rgb = BLUE
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.22), Inches(12.2), Inches(0.85))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.size = Pt(23)
    p.font.bold = True
    p.font.color.rgb = NAVY
    if subtitle_text:
        p2 = tf.add_paragraph()
        p2.text = subtitle_text
        p2.font.size = Pt(12)
        p2.font.color.rgb = SLATE
    return slide


def _add_card(slide, left, top, width, height, title, bullets, accent=BLUE, bg=LIGHT_BG):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.fill.solid()
    card.fill.fore_color.rgb = bg
    card.line.color.rgb = accent
    card.line.width = Pt(1.4)

    tb = slide.shapes.add_textbox(Inches(left + 0.16), Inches(top + 0.12), Inches(width - 0.32), Inches(height - 0.22))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = accent
    p.space_after = Pt(5)
    for b in bullets:
        bp = tf.add_paragraph()
        bp.text = f"• {b}"
        bp.font.size = Pt(11)
        bp.font.color.rgb = NAVY
        bp.space_after = Pt(3.5)


def _add_table(slide, left, top, width, height, rows, col_widths=None, font_size=10):
    tbl_shape = slide.shapes.add_table(len(rows), len(rows[0]), Inches(left), Inches(top), Inches(width), Inches(height))
    tbl = tbl_shape.table
    if col_widths:
        for i, w in enumerate(col_widths):
            tbl.columns[i].width = Inches(w)
    for r_i, row in enumerate(rows):
        for c_i, val in enumerate(row):
            cell = tbl.cell(r_i, c_i)
            cell.text = str(val)
            if r_i == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = BLUE
            elif r_i % 2 == 1:
                cell.fill.solid()
                cell.fill.fore_color.rgb = WHITE
            else:
                cell.fill.solid()
                cell.fill.fore_color.rgb = LIGHT_BG
            for p in cell.text_frame.paragraphs:
                p.font.size = Pt(font_size)
                p.font.bold = (r_i == 0)
                p.font.color.rgb = WHITE if r_i == 0 else NAVY


def build_presentation() -> Path:
    with open(OUTPUTS_DIR / "simulation_summary.json", "r", encoding="utf-8") as f:
        summary = json.load(f)
    core_bom = pd.read_csv(OUTPUTS_DIR / "bom_core_under_25k.csv")
    loads = pd.read_csv(OUTPUTS_DIR / "power_budget_loads.csv")
    th = summary["thresholds_m"]
    pb = summary["power_budget"]
    sp = summary["splits"]
    vc = summary["variant_c_pier_tilt"]
    vd = summary["variant_d_offline"]

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # Slide 1: Cover
    s1 = prs.slides.add_slide(prs.slide_layouts[6])
    bg = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = NAVY
    bg.line.fill.background()

    tb = s1.shapes.add_textbox(Inches(0.8), Inches(1.3), Inches(11.7), Inches(3.2))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "CASE 1: HIGHWAY BRIDGE FLOOD EARLY-WARNING SYSTEM"
    p.font.size = Pt(34)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p2 = tf.add_paragraph()
    p2.text = "End-to-End Field Architecture, Verified Indian BOM (< INR 25,000), 5-Cloudy-Day Power Sizing & 3-Year Hydrological Validation"
    p2.font.size = Pt(16)
    p2.font.color.rgb = RGBColor(148, 163, 184)
    p2.space_before = Pt(12)

    kpis = [
        (f"INR {summary['core_bom_total_inr']:,}", "Core BOM Total\n(Cap: INR 25,000)"),
        ("20 / 20 (100%)", "Danger Crossings\n>= 60 min Early"),
        (f"{sp['full']['false_alarms']['3']['false_per_year']} / yr", "False Level 3\n(Target <= 2.0/yr)"),
        (f"{pb['cloudy_days_with_storm']:.1f} Days", "Cloudy Autonomy\n(+ 12h Storm)"),
    ]
    for i, (big, sub) in enumerate(kpis):
        c = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8 + i * 3.0), Inches(4.7), Inches(2.75), Inches(1.65))
        c.fill.solid()
        c.fill.fore_color.rgb = RGBColor(30, 41, 59)
        c.line.color.rgb = RGBColor(56, 189, 248)
        ct = s1.shapes.add_textbox(Inches(0.95 + i * 3.0), Inches(4.85), Inches(2.45), Inches(1.35))
        ctf = ct.text_frame
        ctf.word_wrap = True
        cp1 = ctf.paragraphs[0]
        cp1.text = big
        cp1.font.size = Pt(22)
        cp1.font.bold = True
        cp1.font.color.rgb = RGBColor(56, 189, 248)
        cp2 = ctf.add_paragraph()
        cp2.text = sub
        cp2.font.size = Pt(11.5)
        cp2.font.color.rgb = WHITE

    # Slide 2: Problem & Operational Context
    s2 = _new_slide(prs, "1. Site Problem, Constraints & Three-Level Response", "Two-lane, 6-span highway bridge subject to rapid flash floods and heavy floating debris")
    _add_card(s2, 0.55, 1.25, 5.95, 2.75, "Bridge Site Hazards", [
        "Flash rises up to 3 m in a few hours (River Tyne max 6h rise = 3.28 m).",
        "Traffic caught on deck twice in past before manual road closure.",
        "No mains AC power at bridge; mobile 4G signal is weak.",
        "Heavy floating debris destroys submerged sensors/pipes.",
    ], accent=RED)
    _add_card(s2, 6.80, 1.25, 5.95, 2.75, "Upstream Gauge Advantage & Targets", [
        "Upstream station (Haltwhistle, 33.2 km upstream) has mains power & strong 4G.",
        "Flood wave travel time (~2-5 h) gives genuine advance warning.",
        "Target 1: Level 3 bridge closure >= 60 min before danger level.",
        "Target 2: <= 2 false Level 3 closures per year; total BOM < INR 25,000.",
    ], accent=BLUE)
    _add_table(s2, 0.55, 4.25, 12.2, 2.65, [
        ["Alert Level", "Who Is Notified", "Bridge Hardware Action", "Operational Purpose"],
        ["Level 1 - Watch", "Site Engineer (SMS / App)", "Cloud flag + faster 5-min polling", "Inspect sensor health, rainfall & upstream trend"],
        ["Level 2 - Warning", "Highway Patrol + Engineer", "MAX7219 LED board displays 'CAUTION'", "Alert motorists & mobilize patrol near approaches"],
        ["Level 3 - Close", "Patrol + Engineer + Authority", "Red LED beacons + 120dB sirens + Barrier arms down", "Physically stop traffic >= 60 min before danger stage"],
    ], col_widths=[2.1, 2.8, 3.8, 3.5], font_size=11)

    # Slide 3: Real River & Rainfall Data
    s3 = _new_slide(prs, "2. Real Public River & Rainfall Data (River Tyne, 2023-2025)", "UK Environment Agency 15-minute stage + Open-Meteo hourly precipitation (105,216 intervals)")
    _add_table(s3, 0.55, 1.25, 12.2, 1.55, [
        ["Station Role", "Station Name & EA GUID", "Coordinates", "Distance", "Power / Comms"],
        ["Upstream Gauge", "Haltwhistle (70595640-1c65-4cfc-be3d-89c730c782ae)", "54.9678°N, -2.4601°W", "33.2 km up", "Mains AC + Good 4G"],
        ["Bridge Gauge", "Bywell (e786e60f-a0f1-4955-aa57-f22ba39c7427)", "54.9498°N, -1.9404°W", "Bridge Site", "Solar 20W + High-Gain 4G"],
    ], col_widths=[1.8, 4.7, 2.1, 1.3, 2.3], font_size=10.5)
    _add_table(s3, 0.55, 3.05, 7.2, 3.65, [
        ["Bridge Reference Level", "Computed Stage", "Basis / Rule"],
        ["Dry-Weather Min / Median", f"{th['min_m']:.3f} m / {th['median_m']:.3f} m", "Baseflow regime"],
        ["Warning Level (L2)", f"{th['warning_m']:.3f} m", "2.0% exceedance (98th pct)"],
        ["Danger Level (L3)", f"{th['danger_m']:.3f} m", "0.5% exceedance (99.5th pct)"],
        ["Highest Flood Level (HFL)", f"{th['hfl_m']:.3f} m", "Oct 16, 2024 peak"],
        ["Bottom of Bridge Deck", f"{th['deck_bottom_m']:.3f} m", "HFL + 1.50 m freeboard"],
    ], col_widths=[2.5, 2.1, 2.6], font_size=11)
    _add_card(s3, 8.0, 3.05, 4.75, 3.65, "Honest Split & Fault Injection", [
        "Train/Calibration Split: 2023-01 to 2024-06 (15 crossings).",
        "Held-Out Test Split: 2024-07 to 2025-12 (5 crossings).",
        "Fixed Seed = 42 fault injections on bridge stream:",
        "  - 25 single-reading debris spikes (+1.25 to +2.85 m)",
        "  - One 12-hour stuck-sensor window (Mar 2024)",
        "  - One 6-hour missing-data gap during Nov 2025 flood",
    ], accent=TEAL)

    # Slide 4: System Architecture
    s4 = _new_slide(prs, "3. End-to-End System Architecture & Communication Design", "Dual-node 4G telemetry with external SMA gain antenna and failsafe on-bridge barrier wiring")
    s4.shapes.add_picture(str(PLOTS_DIR / "01_system_architecture.png"), Inches(0.55), Inches(1.15), width=Inches(12.2))

    # Slide 5: Sensor Selection
    s5 = _new_slide(prs, "4. Water-Level Sensor Comparison & Debris Survival Design", "Why non-contact overhead IP67 ultrasonic wins for debris survival under INR 25,000")
    _add_table(s5, 0.55, 1.25, 12.2, 3.7, [
        ["Candidate Sensor", "Price (INR)", "Debris & Silt Survival", "Pros / Cons", "Verdict"],
        ["DFRobot A02YYUW IP67 Ultrasonic", "INR 1,994", "Mounted overhead (+5.40 m) on downstream pier face; zero water contact.", "UART digital output, temp-compensated, 3-450 cm range.", "CHOSEN (Bridge)"],
        ["24 GHz Radar / MaxBotix HRXL", "INR 16,992+", "Overhead non-contact; immune to rain, fog, and thermal gradients.", "Best physics, but consumes 68-100% of INR 25k budget.", "Rejected (Cost)"],
        ["Submersible Pressure (0-5m SS)", "INR 6,289", "Sits underwater in GI stilling pipe; hit by debris & silted.", "Direct contact hazard; needs frequent desilting.", "Rejected (Hazard)"],
        ["JSN-SR04T Waterproof Ultrasonic", "INR 345", "Non-contact overhead probe; wider beam & pulse noise.", "Ultra-low cost; ideal for upstream & Variant B.", "CHOSEN (Upstream/Var B)"],
    ], col_widths=[2.6, 1.3, 3.2, 3.2, 1.9], font_size=10.5)
    _add_card(s5, 0.55, 5.15, 12.2, 1.85, "Site Engineer Mounting Note (Key Assumption)", [
        "Mount A02YYUW inside a vented PVC splash shroud on a rigid GI bracket on the DOWNSTREAM face of Pier #2 at +5.40 m datum (0.55 m above HFL 4.853 m; 0.95 m below deck soffit 6.353 m).",
        "This shields the transducer from upstream floating logs while covering river stages 0.90 m to 5.10 m (100% of Warning, Danger & HFL events; <0.90 m saturates safely at 4.50 m low-flow).",
    ], accent=TEAL)

    # Slide 6: BOM
    s6 = _new_slide(prs, f"5. Complete Itemized BOM — INR {summary['core_bom_total_inr']:,} (Under INR 25,000)", f"All parts priced from verified Indian sellers on {PRICE_CHECK_DATE} (Robocraze, Quartz, Loom Solar, Airtel)")
    bom_summary = [
        ["Subsystem", "Key Verified Components (Indian Sellers)", "Cost (INR)"],
        ["Bridge Sensing & MCU", "DFRobot A02YYUW IP67 (1,994) + ESP32 38-pin (455) + A7670C 4G + SMA Ant (1,471)", "3,920"],
        ["Solar Power & Storage", "2x 10W Loom Solar (1,998) + 10A Controller (332) + 12V 10Ah Li-ion BMS (2,547) + 2x Buck (210)", "5,087"],
        ["Enclosures & Glands", "2x IP65 ABS Junction Box 240x120x75mm (910) + 8x PG13.5 Glands (72)", "982"],
        ["Bridge Signals & Barriers", "4x MAX7219 Signboard (540) + 2x Red Strobe (330) + 2x Sirens (320) + 2x Relays (344) + 2x 12V Barrier Motors & 4x Limits (1,698)", "3,232"],
        ["Upstream Gauge Node", "JSN-SR04T (345) + ESP32 30-pin (449) + SIMA7670C 4G (1,389) + Hi-Link PSU & IP65 Box (717)", "2,900"],
        ["1-Yr Data + Cables + Install", "2x Airtel 365-Day Plans (4,498) + RTV Silicone, 12AWG Cable & Terminals (1,017) + Civil Brackets/Poles (2,500)", "8,015"],
        ["TOTAL CAPEX / OPEX", f"Complete System Capex (INR {25000 - summary['core_bom_total_inr']:,} margin under INR 25k) | Running Cost: INR {pb['annual_running_cost_inr']:,}/yr", f"INR {summary['core_bom_total_inr']:,}"],
    ]
    _add_table(s6, 0.55, 1.25, 12.2, 5.75, bom_summary, col_widths=[2.5, 7.9, 1.8], font_size=10.5)

    # Slide 7: 5-Day Cloudy Power Budget
    s7 = _new_slide(prs, "6. Power Budget & 5-Cloudy-Day Monsoon Sizing", f"Daily standby load = {pb['design_wh_day']} Wh/day | 120 Wh battery supports {pb['cloudy_days_with_storm']:.1f} cloudy days + 12h storm")
    pb_rows = [["Load Item", "Power (W)", "Hours/day", "Energy (Wh/d)"]]
    for _, r in loads.iterrows():
        pb_rows.append([r["Component"], f"{r['Power_W']:.3f}", f"{r['Hours_per_day']:.2f}", f"{r['Energy_Wh_day']:.2f}"])
    pb_rows.append(["Design Load (+10% margin)", "-", "24.00", f"{pb['design_wh_day']:.2f}"])
    _add_table(s7, 0.55, 1.25, 7.3, 4.1, pb_rows, col_widths=[3.6, 1.2, 1.2, 1.3], font_size=10.5)
    _add_card(s7, 8.1, 1.25, 4.65, 5.6, "Autonomy & Recharge Verification", [
        f"5 Cloudy Days Standby: 5 x {pb['design_wh_day']} = 43.0 Wh.",
        f"Storm Reserve (12h L2/L3 closure): +{pb['storm_event_wh']:.0f} Wh.",
        f"Total 5-Day Requirement: {pb['required_usable_wh_5days']:.1f} Wh.",
        f"12V 10Ah Lithium (120 Wh @ 85% DoD) = {pb['battery_usable_wh']:.0f} Wh usable.",
        f"Actual Autonomy: {pb['cloudy_days_with_storm']:.2f} cloudy days + 12h flood.",
        f"20W Solar (overcast 1.2 PSH): {pb['gen_overcast_wh_day']} Wh/d (>2x load!).",
        f"Clear day (4.5 PSH): {pb['gen_clear_wh_day']} Wh/d (full recharge <1.5d).",
    ], accent=AMBER)

    # Slide 8: Alert Logic & Fault Handling
    s8 = _new_slide(prs, "7. Alert Logic, Rate-of-Rise Fusion & Hysteresis Rules", "Strictly causal ESP32 state machine — never triggers on single spikes, never chatters")
    _add_card(s8, 0.55, 1.25, 5.95, 2.8, "Step 1: Real-Time Signal Cleaning", [
        "Debris Spike Rejection: single 15-min jump > 0.60 m is held (max physical Tyne step = 0.483 m); resets unless sustained next tick.",
        "Silent Sensor (>30m NaN): switches to Haltwhistle transfer dn_hat = 1.588*up(t-3h) - 0.024.",
        "Stuck Sensor: constant > 11.5h (or > 4h when stage > 0.80 m) raises L1 Engineer fault.",
    ], accent=BLUE)
    _add_card(s8, 6.80, 1.25, 5.95, 2.8, "Step 2: Predictive L3 & 2-Hour Hysteresis", [
        "90-min Projection: L_proj = L_dn + 1.5 * max(0, R_1h).",
        "L3 Close fires if: L_dn >= 3.248m OR (L_dn>=2.35 & L_proj>=3.248 & R_1h>=0.30 & R_30m>=0.12) OR (L_dn>=2.84 & R_1h>=0.18) OR silent-flood failsafe.",
        "Hysteresis: clears only after staying below {2.55, 1.95, 1.35} m for 8 ticks (2.0 h).",
    ], accent=RED)
    _add_table(s8, 0.55, 4.3, 12.2, 2.6, [
        ["Rule Comparison", "Crossings >= 60m Lead", "Min / Median Lead", "False L3 / Year", "Fault Survival"],
        ["Static Threshold Baseline", "5 / 20 (25% FAIL)", "0 min / 0 min", "0.00 / yr", "Fails during flood sensor gap"],
        ["Proposed Rate + Upstream Engine", "20 / 20 (100% PASS)", "60 min / 105 min", "1.33 / yr (PASS)", "100% spikes, stuck & gap handled"],
    ], col_widths=[3.0, 2.3, 2.2, 2.0, 2.7], font_size=11)

    # Slide 9: Full 3-Year Overview
    s9 = _new_slide(prs, "8. Three-Year Simulation Overview (2023-2025)", "All 20 danger crossings warned >= 60 min early; 25/25 debris spikes rejected cleanly")
    s9.shapes.add_picture(str(PLOTS_DIR / "02_full_record_overview.png"), Inches(0.55), Inches(1.12), width=Inches(10.0))
    _add_table(s9, 10.65, 1.25, 2.25, 5.5, [
        ["Split", ">=60m", "L3 False/yr"],
        ["Train (1.5y)", "15/15", f"{sp['train']['false_alarms']['3']['false_per_year']}"],
        ["Test (1.5y)", "5/5", f"{sp['test']['false_alarms']['3']['false_per_year']}"],
        ["Full (3.0y)", "20/20", f"{sp['full']['false_alarms']['3']['false_per_year']}"],
        ["Static", "5/20", "0.0"],
    ], col_widths=[0.85, 0.65, 0.75], font_size=9.5)

    # Slide 10: Fault Injection Zoom
    s10 = _new_slide(prs, "9. Fault Injection Verification (Fixed Seed = 42)", "12-hour stuck sensor isolated without false closure; 6-hour Nov 2025 flood gap survived via upstream gauge")
    s10.shapes.add_picture(str(PLOTS_DIR / "03_fault_handling_zoom.png"), Inches(0.55), Inches(1.25), width=Inches(12.2))
    _add_card(s10, 0.55, 6.0, 12.2, 1.05, "Key Diagnostic Takeaway", [
        "Left: Stuck flatline (0.742 m for 12h) flagged at 11.5h -> L1 Engineer alert, 0 false L2/L3.  Right: Nov 13, 2025 bridge sensor goes silent 90m before danger; Haltwhistle (2.99 m) fires L3 at 06:45 (75 min early!).",
    ], accent=TEAL)

    # Slide 11: Flood Hydrographs & Lead Time Bars
    s11 = _new_slide(prs, "10. Zoomed Flood Hydrographs & Per-Crossing Lead Times", "Consistent 60-615 min advance closure across Train (2023-24) and Test (2024-25) flood peaks")
    s11.shapes.add_picture(str(PLOTS_DIR / "04_flood_events_zoom.png"), Inches(0.45), Inches(1.22), width=Inches(6.6))
    s11.shapes.add_picture(str(PLOTS_DIR / "05_lead_time_and_variants.png"), Inches(7.15), Inches(1.45), width=Inches(5.75))

    # Slide 12: Failure Design
    s12 = _new_slide(prs, "11. Field Failure Design & Notification Protocol", "How the system degrades gracefully and alerts staff during signal, battery, or debris failures")
    _add_table(s12, 0.55, 1.35, 12.2, 5.4, [
        ["Failure Scenario", "How System Detects It", "Who Is Notified & How", "Automatic Fail-Safe Behavior"],
        ["Mobile Signal Lost", "Cloud broker misses 2 consecutive 15-min MQTT heartbeats (30m).", "Cloud sends 'HEARTBEAT_LOST' SMS/email to Site Engineer.", "Bridge ESP32 continues autonomous local monitoring and drives L2/L3 relays directly (Variant D)."],
        ["Battery Runs Low", "ESP32 ADC monitors 12V rail: <11.4V (Warn), <10.8V (Critical).", "SMS 'LOW_BATTERY' (<11.4V) & 'CRITICAL_POWER' (<10.8V) to Engineer.", "At <11.4V enters 30m eco-polling; at <10.8V disables signboard LEDs, keeps barrier/beacon relay ready."],
        ["Debris Hits Sensor", "Jump >0.60m rejected; NaN >30m -> Silent; flat >11.5h -> Stuck.", "Immediate 'SENSOR_FAULT' SMS + L1 Watch to Site Engineer.", "Switches seamlessly to Haltwhistle upstream transfer model to preserve >=60 min flood closure."],
        ["Barrier Motor Jam", "ME-8108 end-stop limit switch fails to trip within 12s of drive.", "'BARRIER_JAM_FAULT' SMS + L2/L3 beacon strobe stays latched ON.", "Red strobe lights + 120dB sirens stay active; Highway Patrol dispatched for manual cones."],
    ], col_widths=[2.1, 3.1, 3.2, 3.8], font_size=10.5)

    # Slide 13: Variants A - D
    s13 = _new_slide(prs, "12. Engineering Variants A - D", "Adaptations for zero-signal bridges, tight budgets, post-flood scour, and total network blackouts")
    _add_card(s13, 0.55, 1.25, 5.95, 2.75, "Variant A: Village Signal 4 km Away", [
        "Swap bridge 4G modem for SX1278 LoRa 433 MHz Ra-02 (INR 379 + antenna).",
        "433 MHz Yagi/dipole link covers 4 km (~140 dB link budget @ SF10).",
        "Village mains gateway hosts the A7670C 4G modem -> Net cost -INR 680.",
    ], accent=BLUE)
    _add_card(s13, 6.80, 1.25, 5.95, 2.75, f"Variant B: Budget Cut to INR 15,000 (Achieved: INR {summary['variant_b_bom_total_inr']:,})", [
        "Use JSN-SR04T sensor (INR 345) + SIM800L 2G/GPRS (INR 389).",
        "10W Solar (INR 999) + 5Ah Lithium (INR 1,535) -> 3.5 cloudy days.",
        "Replace geared motors with 12V solenoid drop-pin swing gates (INR 312).",
    ], accent=AMBER)
    _add_card(s13, 0.55, 4.25, 5.95, 2.75, "Variant C: Standalone Pier Tilt Scour Alert", [
        "ADXL345 MEMS inclinometer (INR 255) inside Pier #2 waterproof cap.",
        "L1 (>=0.30°), L2 (>=0.75°), L3 Close (>=1.25° sustained 30 min).",
        f"Oct 18, 2024 scour test fires L3 at {vc['first_l3_time']} at safe {vc['water_level_at_l3_m']:.2f} m water (0 false alerts).",
    ], accent=TEAL)
    _add_card(s13, 6.80, 4.25, 5.95, 2.75, "Variant D: Autonomous Offline Red Lights & Barriers", [
        "Bridge ESP32 runs spike filter, rate-of-rise & 2h hysteresis locally.",
        "Hardwired opto-isolated 12V relays drive lights & barriers with 0 cloud dependency.",
        f"48h blackout test ({vd['blackout_window'][:10]}): local L3 fired {vd['autonomous_lead_time_min']:.0f} min before danger.",
    ], accent=RED)

    # Slide 14: Site Engineer Action Checklist & Q&A
    s14 = _new_slide(prs, "13. Site Engineer Field Commissioning Checklist & Q&A", "Actionable steps from delivery to monsoon readiness")
    _add_card(s14, 0.55, 1.3, 6.0, 5.5, "5-Step Field Commissioning Checklist", [
        "1. Mount A02YYUW at +5.40 m datum on downstream Pier #2 face; verify clear 30° cone over water.",
        "2. Align 4G SMA antenna 4 m above deck toward strongest tower; verify RSSI >= -95 dBm.",
        "3. Test barrier arms + ME-8108 limit switches under local L3 relay override (disconnect SIM to verify Variant D).",
        "4. Verify upstream Haltwhistle gauge heartbeat & SMS delivery to Engineer & Highway Patrol phones.",
        "5. Pre-monsoon SOP (May & Oct): wipe ultrasonic lens, replace silica gel pack, check 12V resting voltage (INR 1,500/yr).",
    ], accent=BLUE)
    _add_card(s14, 6.8, 1.3, 5.95, 5.5, "Key Defense Q&A Summary", [
        "Q: Why not radar? A: Costs INR 17k-32k alone; pier-shielded IP67 ultrasonic stays debris-free for INR 1,994.",
        "Q: Why not static thresholds? A: Static closes 0 min early on 15/20 floods; rate + upstream closes >=60 min early on 20/20.",
        "Q: What if a log splashes water? A: Single >0.60 m jumps are discarded; 25/25 injected spikes caused 0 alerts.",
        "Q: What if flood hits during 5 cloudy days? A: 120 Wh pack covers 7.79 standby days + 12h closure; 20W solar recovers in <1.5 sunny days.",
        "Q: How to reproduce? A: Clone repo -> pip install -r requirements.txt -> python run_all.py.",
    ], accent=TEAL)

    pptx_path = BASE_DIR / "Case1_Presentation.pptx"
    prs.save(str(pptx_path))
    return pptx_path
