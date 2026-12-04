"""Data acquisition, caching, alignment, and bridge threshold computation."""

from io import StringIO
import pandas as pd
import requests

from .config import (
    DATA_CACHE_PATH,
    DECK_FREEBOARD_ABOVE_HFL_M,
    DOWNSTREAM_STATION,
    END_DATE,
    START_DATE,
    UPSTREAM_STATION,
)


def _fetch_ea_15min_series(measure_id: str, start_date: str, end_date: str) -> pd.Series:
    """Download 15-minute river stage readings (meters) from UK EA Hydrology API."""
    url = f"https://environment.data.gov.uk/hydrology/id/measures/{measure_id}/readings.csv"
    resp = requests.get(
        url,
        params={"mineq-date": start_date, "maxeq-date": end_date, "_limit": 200000},
        timeout=90,
    )
    resp.raise_for_status()
    raw = pd.read_csv(StringIO(resp.text))
    series = pd.Series(raw["value"].astype(float).values, index=pd.to_datetime(raw["dateTime"]))
    return series[~series.index.duplicated(keep="first")].sort_index()


def _fetch_openmeteo_hourly_rain(lat: float, lon: float, start_date: str, end_date: str) -> pd.Series:
    """Download hourly historical precipitation (mm/h) from Open-Meteo Archive API."""
    resp = requests.get(
        "https://archive-api.open-meteo.com/v1/archive",
        params={
            "latitude": lat,
            "longitude": lon,
            "start_date": start_date,
            "end_date": end_date,
            "hourly": "precipitation",
            "timezone": "UTC",
        },
        timeout=60,
    )
    resp.raise_for_status()
    hourly = resp.json()["hourly"]
    return pd.Series(hourly["precipitation"], index=pd.to_datetime(hourly["time"]), dtype=float)


def load_or_fetch_data(force_refresh: bool = False) -> pd.DataFrame:
    """Load cached multi-year 15-minute river & rainfall data or fetch and cache it."""
    if DATA_CACHE_PATH.exists() and not force_refresh:
        df = pd.read_csv(DATA_CACHE_PATH, parse_dates=["timestamp"], index_col="timestamp")
    else:
        up = _fetch_ea_15min_series(UPSTREAM_STATION["measure_id"], START_DATE, END_DATE)
        dn = _fetch_ea_15min_series(DOWNSTREAM_STATION["measure_id"], START_DATE, END_DATE)
        rain_hr = _fetch_openmeteo_hourly_rain(
            DOWNSTREAM_STATION["lat"], DOWNSTREAM_STATION["lon"], START_DATE, END_DATE
        )
        idx = pd.date_range(START_DATE, f"{END_DATE} 23:45:00", freq="15min")
        df = pd.DataFrame({
            "up_level_m": up.reindex(idx),
            "dn_level_m": dn.reindex(idx),
            "rain_mm_hr": rain_hr.reindex(idx, method="ffill").fillna(0.0),
        })
        DATA_CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(DATA_CACHE_PATH, index_label="timestamp")

    # Fill isolated <= 1h gaps in the raw public gauge archive cleanly
    df = df.copy()
    df["up_level_m"] = df["up_level_m"].interpolate(limit=4)
    df["dn_level_m"] = df["dn_level_m"].interpolate(limit=4)
    df["rain_mm_hr"] = df["rain_mm_hr"].fillna(0.0)
    return df


def compute_thresholds(df: pd.DataFrame) -> dict:
    """Compute statutory bridge warning, danger, HFL, and deck levels."""
    dn = df["dn_level_m"].dropna()
    warning_m = float(dn.quantile(0.98))    # exceeded 2.0% of the time
    danger_m = float(dn.quantile(0.995))    # exceeded 0.5% of the time
    hfl_m = float(dn.max())
    deck_bottom_m = hfl_m + DECK_FREEBOARD_ABOVE_HFL_M
    return {
        "min_m": float(dn.min()),
        "median_m": float(dn.median()),
        "warning_m": warning_m,
        "danger_m": danger_m,
        "hfl_m": hfl_m,
        "deck_bottom_m": deck_bottom_m,
    }
