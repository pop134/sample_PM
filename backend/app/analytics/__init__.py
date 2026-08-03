"""Weather analytics engine (WBS 1.3): trends, anomalies, forecast accuracy."""

# Metric name → Observation/Forecast column. Shared across analytics modules.
METRIC_COLUMNS = {
    "temperature": "temperature_c",
    "humidity": "humidity_pct",
    "pressure": "pressure_hpa",
    "wind_speed": "wind_speed_ms",
    "precipitation": "precipitation_mm",
}

FORECAST_METRIC_COLUMNS = {
    "temperature": "temperature_c",
    "humidity": "humidity_pct",
    "pressure": "pressure_hpa",
    "wind_speed": "wind_speed_ms",
    "precipitation": "precipitation_mm",
}
