# Monitoring, Logging & Alerting (WBS 1.7.4)

## Logging

Structured logging is configured at startup in
[`app/core/logging.py`](../backend/app/core/logging.py):

- **development** — human-readable single-line logs
- **production** (`ENVIRONMENT=production`) — JSON logs, one object per line,
  ready to ship to Loki / CloudWatch / ELK.

Every HTTP request is logged by `RequestObservabilityMiddleware` with method,
route template, status and duration. Ingestion cycles log new-observation counts.

## Metrics

The service exposes Prometheus-format metrics at **`GET /api/metrics`**:

| Metric | Type | Labels | Meaning |
| ------ | ---- | ------ | ------- |
| `http_requests_total` | counter | `method`, `status` | Requests served |
| `http_errors_total` | counter | — | 5xx responses |

Scrape config example:

```yaml
scrape_configs:
  - job_name: weather-backend
    metrics_path: /api/metrics
    static_configs:
      - targets: ["backend:8000"]
```

Health probes for orchestrators:

- Liveness: `GET /api/health`
- Readiness (checks the DB): `GET /api/health/ready`

## Alerting

Recommended Prometheus alert rules:

```yaml
groups:
  - name: weather-backend
    rules:
      - alert: HighErrorRate
        expr: rate(http_errors_total[5m]) > 0.05
        for: 10m
        labels: { severity: critical }
        annotations:
          summary: "Elevated 5xx error rate on the weather API"

      - alert: IngestionStalled
        # No new requests to the ingestion path in 30m — pair with the
        # ingestion status endpoint (/api/ingestion/status) for a deeper check.
        expr: increase(http_requests_total{status="200"}[30m]) == 0
        for: 30m
        labels: { severity: warning }
        annotations:
          summary: "Weather ingestion may be stalled"
```

Route alerts to your on-call channel via Alertmanager (PagerDuty / Slack /
Opsgenie receivers).
