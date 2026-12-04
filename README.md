# Case 1: Flood Early-Warning System for a Highway Bridge

End-to-end engineering design, Indian-market Bill of Materials (under ₹25,000), 5-day cloudy monsoon power budget, failure-mode design, and multi-year Python simulation for a flood early-warning system protecting a two-lane, 6-span highway bridge.

## 1. Real Public Stations & Data Sources
All simulation data is real 15-minute hydrometric river stage from the **UK Environment Agency (EA) Hydrology API**, paired with hourly historical precipitation from the **Open-Meteo Historical Weather API** aligned to the 15-minute UTC timeline (`2023-01-01` to `2025-12-31`, 105,216 intervals):

| Role | Station Name | River | EA Station GUID / Measure ID | Coordinates | Distance | Site Conditions |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Upstream Gauge** | **Haltwhistle** | River Tyne | `70595640-1c65-4cfc-be3d-89c730c782ae`<br>(`...-level-i-900-m-qualified`) | `54.9678°N, -2.4601°W` | **33.2 km** upstream | Mains AC power, strong 4G LTE |
| **Downstream (Bridge)** | **Bywell** | River Tyne | `e786e60f-a0f1-4955-aa57-f22ba39c7427`<br>(`...-level-i-900-m-qualified`) | `54.9498°N, -1.9404°W` | Bridge site | Off-grid solar, weak 4G (high-gain SMA antenna) |

- **Caching & Reproducibility:** The raw API dataset is cached at `data/cache/tyne_2023_2025.csv` so runs execute deterministically offline. Pass `--refresh` to re-download live from UK EA & Open-Meteo.
- **Computed Bridge Levels (Full Record):**
  - **Minimum Stage:** `0.318 m` | **Median Stage:** `0.788 m`
  - **Warning Level (2.0% exceedance):** `2.322 m`
  - **Danger Level (0.5% exceedance):** `3.248 m`
  - **Highest Flood Level (HFL):** `4.853 m`
  - **Bottom of Bridge Deck (`HFL + 1.5 m`):** `6.353 m`

## 2. Quickstart (Run in 4 Commands)
```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
python run_all.py
```
*(Optional: run `python run_all.py --refresh` to re-fetch live public API data, or `python build_deliverables.py` to regenerate `Case1_Design_Pack.pdf` and `Case1_Presentation.pptx`.)*

## 3. Repository Structure
- `run_all.py` — Main pipeline executing data loading, fault injection, causal alert simulation, honest train/test evaluation, Variant A–D analysis, BOM/power calculations, and chart generation.
- `build_deliverables.py` — Generates `Case1_Design_Pack.pdf` and `Case1_Presentation.pptx` directly from simulation outputs and plots.
- `src/config.py` — Station IDs, date splits (`Train: 2023-01..2024-06`, `Test: 2024-07..2025-12`), fixed `RANDOM_SEED = 42`, and calibrated rule thresholds.
- `src/data_loader.py` — UK EA Hydrology & Open-Meteo API client, local CSV cache, and threshold calculator.
- `src/fault_injector.py` — Fixed-seed (`42`) injector: **25 single-reading debris spikes**, **one 12-hour stuck-sensor window**, and **one 6-hour flood-time gap**.
- `src/alert_engine.py` — Strictly causal 3-level state machine using rate-of-rise (`R_1h`, `R_30m`), 90-min linear projection, upstream Haltwhistle wave tracking, single-spike rejection, stuck/silent fault detection, and 2-hour clearance hysteresis.
- `src/evaluate.py` — Per-crossing lead-time calculation and episode-based false-alarm accounting across Train, Test, Full Record, and Static Baseline.
- `src/variants.py` — Simulations for Variant C (standalone ADXL345 pier-tilt scour detection) and Variant D (48-hour offline autonomous barrier operation).
- `src/bom_and_power.py` — Verified Indian-seller BOMs (`Core < ₹25,000`, `Variant B < ₹15,000`, price check date `2026-12-04`) and 5-day cloudy monsoon power budget.
- `src/plots.py` — Generates high-DPI architecture and simulation figures in `plots/`.
- `outputs/` — Exported CSVs (`crossing_lead_times.csv`, `bom_core_under_25k.csv`, `bom_variant_b_under_15k.csv`, `power_budget_loads.csv`) and `simulation_summary.json`.

## 4. Key Engineering Assumptions
1. **Sensor Mounting Geometry:** The primary `DFRobot A02YYUW` IP67 ultrasonic probe (`0.30–4.50 m` range) is mounted in a vented splash shroud on the **downstream face of Pier #2 at `+5.40 m` gauge datum** (`0.55 m` above HFL `4.853 m`, `0.95 m` below deck soffit `6.353 m`), keeping it above floodwater and floating debris while resolving stages `0.90–5.10 m` (100% of Warning, Danger, and HFL events; stages `<0.90 m` read `4.50 m` safe low-flow baseline).
2. **Train/Test Split Discipline:** All alert parameters and the upstream lagged regression (`dn ~ 1.588 * up(t-3h) - 0.024`) are calibrated strictly on `2023-01-01..2024-06-30` and evaluated out-of-sample on `2024-07-01..2025-12-31` as well as the full 3-year record.
3. **Price & Installation Estimates:** Electronic/solar component prices are verified catalog prices from Robocraze, Quartz Components, Loom Solar, and Airtel India as of `2026-12-04`; civil GI cantilever brackets, PVC barrier boom poles, and grouting are estimated at ₹2,500 (local PWD contractor rate).
4. **Variant C Scour Assumptions:** Baseline pier tilt is `0.05° ± 0.015°` thermal diurnal cycle + `0.008°` Gaussian noise; post-flood scour is modeled as a sigmoid creep to `+1.85°` starting 18 hours after the Oct 2024 HFL flood peak while river stage is receding (`1.32 m` at L3 closure).
