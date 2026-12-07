# AeroQ: Quantum-AI Autonomous UAV Swarm for Dynamic Disaster Search and Rescue

AeroQ is a research-oriented simulation platform integrating **Qiskit QAOA mission optimization**, **PyTorch + PennyLane hybrid quantum deep learning**, **risk-aware A* pathfinding**, and **dynamic fault-triggered mission replanning** for disaster search-and-rescue UAV swarms.

> **Research & Simulation Disclaimer:** AeroQ is a software-based simulation prototype. It does not control real aircraft, and all telemetry, faults, and environmental conditions are simulated. All quantum circuits execute on local simulators (`StatevectorSampler`, `AerSimulator`, PennyLane `default.qubit`), not physical quantum hardware.

---

## Architecture

```
Next.js 15 Frontend (apps/web)  <-- HTTP / Polling -->  FastAPI Backend (backend/aeroq)
  - Command Center & Scenarios                            - Qiskit QAOA & Classical Baselines
  - React Leaflet + OSM Live Map                          - PyTorch GRU + PennyLane VQC
  - Quantum Lab & AI Health Lab                           - Risk-Aware A* Routing & Sim Engine
  - Analytics & CSV/JSON Export                           - PostgreSQL 16 (SQLAlchemy + Alembic)
```

## Quick Start (Docker Compose)

1. Copy `.env.example` to `.env`:
   ```powershell
   Copy-Item .env.example .env
   ```
2. Build and launch PostgreSQL, FastAPI backend, and Next.js frontend:
   ```powershell
   docker compose up --build
   ```
3. Open:
   - Frontend: `http://localhost:3000`
   - Backend API & Swagger Docs: `http://localhost:8000/docs`

### Useful Docker Commands

- Stop containers: `docker compose down`
- View logs: `docker compose logs -f backend`
- Run migrations: `docker compose exec backend alembic upgrade head`
- Seed sample scenarios: `docker compose exec backend python -m aeroq.database.seed`
- Run tests: `docker compose exec backend pytest -v`

## Local Development (Without Docker)

### Backend (Windows PowerShell)
```powershell
cd backend
.\.venv\Scripts\python.exe -m aeroq.ml.train
.\.venv\Scripts\uvicorn.exe aeroq.main:app --reload --port 8000
```

### Frontend
```powershell
cd apps/web
npm install
npm run dev
```

## Testing

```powershell
cd backend
.\.venv\Scripts\pytest.exe -v
```

## Documentation

- [System Architecture](docs/architecture.md)
- [Implementation Plan](docs/implementation-plan.md)
- [Database Schema](docs/database-schema.md)
- [Quantum Formulation](docs/quantum-formulation.md)
- [AI & Hybrid Quantum Models](docs/ai-models.md)
- [API Documentation](docs/api-documentation.md)
- [Deployment Guide](docs/deployment.md)
