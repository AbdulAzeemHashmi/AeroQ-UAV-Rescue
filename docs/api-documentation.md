# AeroQ REST API Documentation

Interactive OpenAPI/Swagger documentation is available at `/docs` when the FastAPI backend is running.

## Endpoints Summary

- `GET /api/health` — Backend, database, quantum, and AI readiness checks
- `GET /api/scenarios`, `POST /api/scenarios`, `GET /api/scenarios/{id}`, `DELETE /api/scenarios/{id}`
- `GET /api/drones`, `GET /api/drones/{id}`, `GET /api/drones/{id}/telemetry`
- `POST /api/simulations`, `GET /api/simulations`, `GET /api/simulations/{id}/state`, `POST /api/simulations/{id}/step`, `POST /api/simulations/{id}/pause`, `POST /api/simulations/{id}/resume`, `POST /api/simulations/{id}/inject-fault`
- `POST /api/quantum/optimize`, `POST /api/quantum/benchmark`, `GET /api/quantum/results`
- `POST /api/ai/train`, `POST /api/ai/predict`, `GET /api/ai/models`, `GET /api/ai/metrics`
- `POST /api/routing/plan`
- `GET /api/analytics/overview`
