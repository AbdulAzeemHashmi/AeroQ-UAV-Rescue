# AeroQ: Quantum-AI Autonomous UAV Swarm for Dynamic Disaster Search and Rescue

**AeroQ** is a research-oriented quantum-AI software engineering project that coordinates autonomous UAV swarms in simulated disaster search-and-rescue operations. It unifies **Qiskit QAOA mission optimization**, **PyTorch + PennyLane hybrid quantum deep learning**, **risk-aware A* pathfinding**, and **dynamic fault-triggered mission replanning**.

> **Scope & Scientific Honesty Notice:** AeroQ is a software-based simulation and research prototype. It does not control real aircraft, and all telemetry, faults, and environmental conditions are simulated. Quantum circuits execute on local simulators (`StatevectorSampler`, `AerSimulator`, PennyLane `default.qubit`), not physical quantum hardware.

---

## Technology Stack

| Layer | Technologies |
|---|---|
| **Frontend** | Next.js 15, React 19, TypeScript, Tailwind CSS v4, Lucide React, React Leaflet + OpenStreetMap, Recharts, Zustand, TanStack Query, Zod |
| **Backend** | Python 3.12, FastAPI, Uvicorn, Pydantic v2, NetworkX, NumPy, SciPy, Pandas |
| **Quantum Computing** | Qiskit 2.6+, Qiskit Aer 0.17+, Qiskit Algorithms, Qiskit Optimization, PennyLane 0.45+, PennyLane-Qiskit |
| **AI / Machine Learning** | PyTorch 2.x (CPU), PennyLane `TorchLayer`, Scikit-learn |
| **Database** | PostgreSQL 16 (Docker) / Supabase PostgreSQL & REST, SQLAlchemy 2.x, Alembic, `psycopg[binary]` |
| **DevOps & Testing** | Docker, Docker Compose, Pytest, HTTPX, Vercel (Frontend) |

---

## Required Libraries to Install

### Python Backend (`backend/requirements.txt` & `backend/requirements-dev.txt`)
- **API & DB:** `fastapi`, `uvicorn[standard]`, `pydantic`, `pydantic-settings`, `sqlalchemy`, `alembic`, `psycopg[binary]`
- **Scientific & Routing:** `numpy`, `scipy`, `pandas`, `networkx`
- **Quantum:** `qiskit`, `qiskit-aer`, `qiskit-algorithms`, `qiskit-optimization`, `pennylane`, `pennylane-qiskit`
- **AI / ML:** `torch`, `scikit-learn`
- **Dev / Testing (`requirements-dev.txt`):** `pytest`, `pytest-asyncio`, `httpx`, `matplotlib`

### Frontend (`apps/web/package.json`)
- `next`, `react`, `react-dom`, `typescript`, `@tanstack/react-query`, `zustand`, `zod`
- `leaflet`, `react-leaflet`, `@types/leaflet`, `recharts`, `lucide-react`, `tailwindcss`, `@tailwindcss/postcss`

---

## File & Folder Structure

```text
AeroQ-UAV-Rescue/
├── apps/web/                         # Next.js 15 Aerospace Command & Control Frontend
│   ├── app/
│   │   ├── page.tsx                  # Landing Page
│   │   ├── dashboard/page.tsx        # Command Center Dashboard
│   │   ├── scenarios/page.tsx        # Disaster Scenario Builder
│   │   ├── drones/page.tsx           # Drone Fleet Management
│   │   ├── simulations/page.tsx      # Live Simulation + React Leaflet Map
│   │   ├── quantum-lab/page.tsx      # QAOA Circuit, Histogram & Classical Benchmarks
│   │   ├── ai-lab/page.tsx           # Classical GRU vs Hybrid Quantum GRU Lab
│   │   ├── analytics/page.tsx        # Performance Analytics & CSV/JSON Export
│   │   ├── history/page.tsx          # Simulation History
│   │   └── about/page.tsx            # Scientific Honesty & Methodology
│   ├── components/
│   │   ├── layout/                   # AppShell, Sidebar, QueryClient Providers
│   │   └── maps/                     # SimulationMap (React Leaflet + OSM)
│   ├── lib/api.ts                    # Typed REST API Client
│   ├── store/simStore.ts             # Zustand Simulation State
│   ├── Dockerfile
│   ├── vercel.json
│   └── package.json
├── backend/
│   ├── aeroq/
│   │   ├── main.py                   # FastAPI App Entrypoint & CORS
│   │   ├── api/                      # health, scenarios, drones, simulations, quantum, ai, routing, analytics
│   │   ├── core/                     # config.py, logging.py, exceptions.py
│   │   ├── database/                 # base.py, connection.py, models.py, repositories.py, seed.py, supabase_client.py
│   │   ├── ml/                       # dataset_generator.py, preprocessing.py, classical_model.py, quantum_layer.py, hybrid_model.py, train.py, evaluate.py, predict.py
│   │   ├── orchestration/            # mission_controller.py (AI -> QAOA -> A* replanning loop)
│   │   ├── quantum/                  # qubo_builder.py, qaoa_solver.py, circuit_builder.py, noise_models.py, decoder.py, result_validator.py, classical_baselines.py
│   │   ├── routing/                  # astar.py, collision_checker.py, energy_model.py
│   │   ├── schemas/                  # Pydantic request/response schemas
│   │   ├── services/                 # simulation_service.py
│   │   └── simulation/               # drone.py, engine.py
│   ├── alembic/                      # Alembic migrations (e598ad6c4771_initial_schema.py)
│   ├── models/                       # Trained checkpoints (classical_gru.pt, hybrid_qgru.pt, ml_metrics.json)
│   ├── tests/                        # Pytest suite (routing, quantum, ML, API & dynamic replanning)
│   ├── alembic.ini
│   ├── pyproject.toml
│   ├── requirements.txt
│   ├── requirements-dev.txt
│   └── Dockerfile
├── docs/                             # Architecture, DB Schema, Quantum, AI, API, Deployment, Experiments, Supabase SQL
├── scripts/                          # generate_dataset.py, train_models.py, seed_database.py
├── docker-compose.yml                # Frontend + Backend + PostgreSQL 16
├── .env.example
└── README.md
```

---

## Setup & Installation (Windows PowerShell)

### 1. Environment Configuration & Supabase
Copy `.env.example` to `.env` (and optionally `apps/web/.env.local` for frontend public vars):
```powershell
Copy-Item .env.example .env
```
- **Local PostgreSQL (Docker):** Uses `DATABASE_URL=postgresql+psycopg://aeroq:localpassword@database:5432/aeroq_db`.
- **Supabase:** Set `SUPABASE_URL`, `SUPABASE_ANON_KEY`, and `SUPABASE_SERVICE_ROLE_KEY` in `.env` (and `NEXT_PUBLIC_SUPABASE_URL` / `NEXT_PUBLIC_SUPABASE_ANON_KEY` in `apps/web/.env.local`). To create the schema directly in Supabase, paste [docs/supabase_schema.sql](docs/supabase_schema.sql) into the Supabase SQL Editor, or set `DATABASE_URL` to your Supabase Postgres URI and run `alembic upgrade head`.

### 2. Install Backend Dependencies
```powershell
cd backend
uv venv .venv --python 3.12
uv pip install --python .venv\Scripts\python.exe -r requirements-dev.txt
```

### 3. Install Frontend Dependencies
```powershell
cd apps\web
npm install
```

---

## Commands to Run the Application

### Option A: Local Development (Recommended on Windows)
1. **Train AI Models (if `backend/models/` checkpoints are not present):**
   ```powershell
   cd backend
   .\.venv\Scripts\python.exe -m aeroq.ml.train
   ```
2. **Apply Database Migrations & Seed Sample Scenarios:**
   ```powershell
   cd backend
   .\.venv\Scripts\alembic.exe upgrade head
   .\.venv\Scripts\python.exe -m aeroq.database.seed
   ```
3. **Start FastAPI Backend (`http://localhost:8000`, Swagger at `/docs`):**
   ```powershell
   cd backend
   .\.venv\Scripts\uvicorn.exe aeroq.main:app --reload --port 8000
   ```
4. **Start Next.js Frontend (`http://localhost:3000`):**
   ```powershell
   cd apps\web
   npm run dev
   ```

### Option B: Docker Compose (Frontend + Backend + PostgreSQL 16)
```powershell
docker compose up --build
```
Useful Docker commands:
- Stop containers: `docker compose down`
- View logs: `docker compose logs -f backend`
- Run migrations inside container: `docker compose exec backend alembic upgrade head`
- Seed sample data: `docker compose exec backend python -m aeroq.database.seed`
- Run tests inside container: `docker compose exec backend pytest -v`

---

## How to Check & Verify the Simulation

### 1. Automated Verification (Pytest + Next.js Build)
```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest -v
```
```powershell
cd apps\web
npm run build
```

### 2. End-to-End Simulation Walkthrough (UI)
1. Open `http://localhost:3000/simulations`.
2. Select **Metro Sector 7 Earthquake** and **QAOA Optimizer**, then click **Deploy Swarm**.
3. Observe QAOA assigning drones to rescue targets and **A\*** rendering obstacle-avoiding routes on the OpenStreetMap canvas.
4. Click **Fault** next to any in-flight drone to inject a simulated motor degradation fault.
5. On the next simulation tick, the **Hybrid Quantum GRU** detects the degraded telemetry, recalls the damaged UAV to base, and triggers **dynamic QAOA + A\* replanning** for the remaining fleet.
6. Inspect circuit histograms & classical benchmarks at `/quantum-lab`, model curves & confusion matrix at `/ai-lab`, past runs at `/history`, and export CSV/JSON at `/analytics`.

### 3. API Simulation Smoke Check (PowerShell)
```powershell
# 1. Check backend, DB, Supabase, Quantum, and AI readiness
Invoke-RestMethod http://localhost:8000/api/health

# 2. Deploy Earthquake simulation with QAOA + A*
$sim = Invoke-RestMethod -Method Post http://localhost:8000/api/simulations -ContentType "application/json" -Body '{"scenario_id":"scn-earthquake-01","assignment_method":"qaoa","auto_dispatch":true}'
$simId = $sim.simulation_id

# 3. Step simulation forward
Invoke-RestMethod -Method Post "http://localhost:8000/api/simulations/$simId/step"

# 4. Inject fault on first assigned drone and step -> triggers AI detection & replanning
$droneId = $sim.dispatch.assignments[0].drone_id
Invoke-RestMethod -Method Post "http://localhost:8000/api/simulations/$simId/inject-fault" -ContentType "application/json" -Body "{`"drone_id`":`"$droneId`",`"fault_mode`":`"motor_degradation`"}"
Invoke-RestMethod -Method Post "http://localhost:8000/api/simulations/$simId/step"
```

---

## Documentation Index

- [System Architecture](docs/architecture.md)
- [Implementation Plan & Checklist](docs/implementation-plan.md)
- [Database Schema & ER Diagram](docs/database-schema.md)
- [Supabase PostgreSQL Schema](docs/supabase_schema.sql)
- [Quantum QUBO & QAOA Formulation](docs/quantum-formulation.md)
- [AI & Hybrid Quantum Deep Learning](docs/ai-models.md)
- [Experimental Benchmarks](docs/experiments.md)
- [API Documentation](docs/api-documentation.md)
- [Deployment Guide](docs/deployment.md)
