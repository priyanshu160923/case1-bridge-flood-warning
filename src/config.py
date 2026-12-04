"""Configuration, station metadata, and calibrated parameters for Case 1."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_CACHE_PATH = BASE_DIR / "data" / "cache" / "tyne_2023_2025.csv"
PLOTS_DIR = BASE_DIR / "plots"
OUTPUTS_DIR = BASE_DIR / "outputs"

RANDOM_SEED = 42
PRICE_CHECK_DATE = "2026-12-04"

# Real public gauging stations (UK Environment Agency Hydrology API)
RIVER_NAME = "River Tyne"
UPSTREAM_STATION = {
    "name": "Haltwhistle",
    "station_guid": "70595640-1c65-4cfc-be3d-89c730c782ae",
    "measure_id": "70595640-1c65-4cfc-be3d-89c730c782ae-level-i-900-m-qualified",
    "lat": 54.9678,
    "lon": -2.4601,
    "site_notes": "Mains power available, strong 4G LTE coverage",
}
DOWNSTREAM_STATION = {
    "name": "Bywell (Highway Bridge Site)",
    "station_guid": "e786e60f-a0f1-4955-aa57-f22ba39c7427",
    "measure_id": "e786e60f-a0f1-4955-aa57-f22ba39c7427-level-i-900-m-qualified",
    "lat": 54.9498,
    "lon": -1.9404,
    "site_notes": "No mains power (solar + LiFePO4), weak 4G signal (external high-gain antenna)",
}
GAUGE_DISTANCE_KM = 33.2

START_DATE = "2023-01-01"
END_DATE = "2025-12-31"
TRAIN_END = "2024-06-30 23:45:00"
TEST_START = "2024-07-01 00:00:00"

# Bridge clearance assumption: bottom of deck is 1.50 m above HFL
DECK_FREEBOARD_ABOVE_HFL_M = 1.50

# Fault injection parameters (deterministic via RANDOM_SEED)
NUM_DEBRIS_SPIKES = 25
STUCK_WINDOW_START = "2024-03-10 06:00:00"
STUCK_DURATION_STEPS = 48  # 12 hours at 15-min intervals
FLOOD_GAP_START = "2025-11-13 06:30:00"
FLOOD_GAP_STEPS = 24       # 6 hours during Nov 2025 flood event (Test period)

# Alert engine parameters (calibrated on 2023-01 to 2024-06 training split)
MAX_REAL_15MIN_STEP_M = 0.60      # Max observed real 15-min change in training split < 0.50 m
STUCK_TICKS_ELEVATED = 16         # 4 hours constant when level > 0.80 m
STUCK_TICKS_BASEFLOW = 46         # 11.5 hours constant during baseflow (max natural = 40 ticks)
SILENT_TICKS_FAULT = 2            # 30 min missing -> silent fallback; 60 min -> notify engineer
HYSTERESIS_CLEAR_TICKS = 8        # 2.0 hours continuously below clear threshold
PROJ_HORIZON_H = 1.50             # 90-minute linear rate-of-rise projection
