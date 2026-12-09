<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=gradient&customColorList=12,14,20,24&height=240&section=header&text=AeroQ&fontSize=80&fontColor=ffffff&animation=fadeIn&fontAlignY=36&desc=Quantum%20AI%20Autonomous%20UAV%20Swarm%20for%20Disaster%20Search%20and%20Rescue&descSize=20&descAlignY=58" alt="AeroQ banner" width="100%"/>

<a href="https://github.com/AbdulAzeemHashmi/AeroQ-UAV-Rescue">
  <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=600&size=22&pause=1200&color=00D4FF&center=true&vCenter=true&width=820&lines=Drones+that+think+together;QAOA+assigns+the+rescue+targets;A*+finds+safe+routes+around+obstacles;Hybrid+Quantum+GRU+detects+faults;The+swarm+replans+itself+in+real+time" alt="Typing animation" />
</a>

<br/>

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![Next.js](https://img.shields.io/badge/Next.js-15-000000?style=for-the-badge&logo=nextdotjs&logoColor=white)
![React](https://img.shields.io/badge/React-19-61DAFB?style=for-the-badge&logo=react&logoColor=black)
![Qiskit](https://img.shields.io/badge/Qiskit-2.6+-6929C4?style=for-the-badge&logo=qiskit&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-2.x-EE4C2C?style=for-the-badge&logo=pytorch&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![Status](https://img.shields.io/badge/Status-Research%20Prototype-orange?style=for-the-badge)

<br/>

<img src="https://skillicons.dev/icons?i=python,fastapi,pytorch,sklearn,numpy,pandas,nextjs,react,ts,tailwind,postgres,supabase,docker,vercel,powershell,git&perline=16" alt="Tech icons" />

</div>

<img src="https://capsule-render.vercel.app/api?type=rect&color=gradient&customColorList=12,14,20,24&height=3" width="100%" alt="divider"/>

## Table of Contents

- [About the Project](#about-the-project)
- [Scope and Scientific Honesty Notice](#scope-and-scientific-honesty-notice)
- [Key Features](#key-features)
- [How It Works](#how-it-works)
- [Technology Stack](#technology-stack)
- [Required Libraries](#required-libraries)
- [Project Structure](#project-structure)
- [Setup and Installation](#setup-and-installation)
- [Run the Application](#run-the-application)
- [Verify the Simulation](#verify-the-simulation)
- [Main API Endpoints](#main-api-endpoints)
- [Troubleshooting](#troubleshooting)
- [Documentation Index](#documentation-index)
- [Roadmap](#roadmap)
- [Contributing](#contributing)
- [Author](#author)

<img src="https://capsule-render.vercel.app/api?type=rect&color=gradient&customColorList=12,14,20,24&height=3" width="100%" alt="divider"/>

## About the Project

**AeroQ** is a research project that shows how a swarm of drones can work together after a disaster, such as an earthquake or a flood. The drones search for people who need help, and the system decides which drone should go to which target.

AeroQ joins four main ideas in one software system:

| Idea | What it does | Tool used |
|---|---|---|
| **Mission optimization** | Assigns each drone to the best rescue target | Qiskit QAOA |
| **Hybrid quantum deep learning** | Reads drone telemetry and detects faults | PyTorch + PennyLane |
| **Safe pathfinding** | Finds routes that avoid obstacles and risky zones | Risk aware A* |
| **Dynamic replanning** | Builds a new plan when a drone fails | Mission controller |

<img src="https://capsule-render.vercel.app/api?type=rect&color=gradient&customColorList=12,14,20,24&height=3" width="100%" alt="divider"/>

## Scope and Scientific Honesty Notice

> **Please read this first.**
>
> AeroQ is a **software simulation and research prototype**.
>
> - It does **not** control real aircraft.
> - All telemetry, faults, and weather or terrain conditions are **simulated**.
> - Quantum circuits run on **local simulators** (`StatevectorSampler`, `AerSimulator`, and PennyLane `default.qubit`). They do **not** run on real quantum hardware.
> - Results should be read as experiments, not as proof of real world quantum advantage.

<img src="https://capsule-render.vercel.app/api?type=rect&color=gradient&customColorList=12,14,20,24&height=3" width="100%" alt="divider"/>

## Key Features

<table>
<tr>
<td width="50%" valign="top">

### Quantum Mission Optimizer
- Builds a QUBO model for drone to target assignment
- Solves it with **QAOA** on local simulators
- Compares results with classical baselines
- Supports noise models and result validation

</td>
<td width="50%" valign="top">

### Hybrid Quantum GRU
- Classical GRU model and Hybrid Quantum GRU model
- Uses PennyLane `TorchLayer` inside PyTorch
- Detects degraded telemetry such as motor faults
- Shows training curves and confusion matrix

</td>
</tr>
<tr>
<td width="50%" valign="top">

### Risk Aware A* Routing
- Avoids obstacles and danger zones
- Uses an energy model for each drone
- Includes a collision checker
- Draws routes live on an OpenStreetMap map

</td>
<td width="50%" valign="top">

### Dynamic Replanning
- Inject a fault into any flying drone
- AI detects the fault on the next tick
- Damaged drone returns to base
- QAOA and A* replan for the remaining fleet

</td>
</tr>
<tr>
<td width="50%" valign="top">

### Command Center Frontend
- Dashboard, scenario builder, fleet manager
- Live simulation map with React Leaflet
- Quantum Lab and AI Lab pages
- Analytics with CSV and JSON export

</td>
<td width="50%" valign="top">

### Data and DevOps
- PostgreSQL 16 with Docker, or Supabase
- SQLAlchemy 2.x and Alembic migrations
- Pytest test suite
- One command start with Docker Compose

</td>
</tr>
</table>

<img src="https://capsule-render.vercel.app/api?type=rect&color=gradient&customColorList=12,14,20,24&height=3" width="100%" alt="divider"/>

## How It Works

### System Architecture

```mermaid
flowchart LR
    U[User Browser] --> W[Next.js 15 Frontend]
    W -->|REST API| A[FastAPI Backend]
    A --> M[Mission Controller]
    M --> Q[Quantum Module<br/>QUBO + QAOA]
    M --> R[Routing Module<br/>Risk aware A*]
    M --> I[AI Module<br/>GRU and Hybrid QGRU]
    M --> S[Simulation Engine<br/>Drones and Faults]
    A --> D[(PostgreSQL 16<br/>or Supabase)]
    Q --> SIM[Local Quantum Simulators]
    I --> SIM
```

### Mission Loop

```mermaid
sequenceDiagram
    participant User
    participant API as FastAPI
    participant QAOA as QAOA Solver
    participant AStar as A* Router
    participant AI as Hybrid Quantum GRU
    participant Sim as Simulation Engine

    User->>API: Deploy swarm
    API->>QAOA: Assign drones to targets
    QAOA-->>API: Best assignment
    API->>AStar: Plan safe routes
    AStar-->>API: Routes
    API->>Sim: Start simulation
    User->>Sim: Inject fault
    Sim->>AI: Send degraded telemetry
    AI-->>Sim: Fault detected
    Sim->>API: Recall damaged drone
    API->>QAOA: Replan for remaining fleet
    API->>AStar: Plan new routes
    API-->>User: Updated mission on the map
```

### Mission Pipeline at a Glance

```text
  Scenario  ->  QUBO Model  ->  QAOA Assignment  ->  A* Routes  ->  Live Simulation
                                       ^                                   |
                                       |                                   v
                              Dynamic Replanning  <-  Fault Detection (Hybrid QGRU)
```

<img src="https://capsule-render.vercel.app/api?type=rect&color=gradient&customColorList=12,14,20,24&height=3" width="100%" alt="divider"/>

## Technology Stack

| Layer | Technologies |
|---|---|
| **Frontend** | Next.js 15, React 19, TypeScript, Tailwind CSS v4, Lucide React, React Leaflet + OpenStreetMap, Recharts, Zustand, TanStack Query, Zod |
| **Backend** | Python 3.12, FastAPI, Uvicorn, Pydantic v2, NetworkX, NumPy, SciPy, Pandas |
| **Quantum Computing** | Qiskit 2.6+, Qiskit Aer 0.17+, Qiskit Algorithms, Qiskit Optimization, PennyLane 0.45+, PennyLane-Qiskit |
| **AI and Machine Learning** | PyTorch 2.x (CPU), PennyLane `TorchLayer`, Scikit-learn |
| **Database** | PostgreSQL 16 (Docker) or Supabase PostgreSQL and REST, SQLAlchemy 2.x, Alembic, `psycopg[binary]` |
| **DevOps and Testing** | Docker, Docker Compose, Pytest, HTTPX, Vercel (Frontend) |

<img src="https://capsule-render.vercel.app/api?type=rect&color=gradient&customColorList=12,14,20,24&height=3" width="100%" alt="divider"/>

## Required Libraries

<details>
<summary><b>Python Backend</b> (<code>backend/requirements.txt</code> and <code>backend/requirements-dev.txt</code>)</summary>

- **API and Database:** `fastapi`, `uvicorn[standard]`, `pydantic`, `pydantic-settings`, `sqlalchemy`, `alembic`, `psycopg[binary]`
- **Scientific and Routing:** `numpy`, `scipy`, `pandas`, `networkx`
- **Quantum:** `qiskit`, `qiskit-aer`, `qiskit-algorithms`, `qiskit-optimization`, `pennylane`, `pennylane-qiskit`
- **AI and ML:** `torch`, `scikit-learn`
- **Dev and Testing** (`requirements-dev.txt`): `pytest`, `pytest-asyncio`, `httpx`, `matplotlib`

</details>

<details>
<summary><b>Frontend</b> (<code>apps/web/package.json</code>)</summary>

- `next`, `react`, `react-dom`, `typescript`, `@tanstack/react-query`, `zustand`, `zod`
- `leaflet`, `react-leaflet`, `@types/leaflet`, `recharts`, `lucide-react`, `tailwindcss`, `@tailwindcss/postcss`

</details>

<img src="https://capsule-render.vercel.app/api?type=rect&color=gradient&customColorList=12,14,20,24&height=3" width="100%" alt="divider"/>

## Project Structure

```text
AeroQ-UAV-Rescue/
├── apps/web/                         # Next.js 15 command and control frontend
│   ├── app/
│   │   ├── page.tsx                  # Landing page
│   │   ├── dashboard/page.tsx        # Command center dashboard
│   │   ├── scenarios/page.tsx        # Disaster scenario builder
│   │   ├── drones/page.tsx           # Drone fleet management
│   │   ├── simulations/page.tsx      # Live simulation + React Leaflet map
│   │   ├── quantum-lab/page.tsx      # QAOA circuit, histogram, classical benchmarks
│   │   ├── ai-lab/page.tsx           # Classical GRU vs Hybrid Quantum GRU lab
│   │   ├── analytics/page.tsx        # Performance analytics and CSV/JSON export
│   │   ├── history/page.tsx          # Simulation history
│   │   └── about/page.tsx            # Scientific honesty and methodology
│   ├── components/
│   │   ├── layout/                   # AppShell, Sidebar, QueryClient providers
│   │   └── maps/                     # SimulationMap (React Leaflet + OSM)
│   ├── lib/api.ts                    # Typed REST API client
│   ├── store/simStore.ts             # Zustand simulation state
│   ├── Dockerfile
│   ├── vercel.json
│   └── package.json
├── backend/
│   ├── aeroq/
│   │   ├── main.py                   # FastAPI entrypoint and CORS
│   │   ├── api/                      # health, scenarios, drones, simulations, quantum, ai, routing, analytics
│   │   ├── core/                     # config.py, logging.py, exceptions.py
│   │   ├── database/                 # base, connection, models, repositories, seed, supabase_client
│   │   ├── ml/                       # dataset_generator, preprocessing, classical_model, quantum_layer,
│   │   │                             # hybrid_model, train, evaluate, predict
│   │   ├── orchestration/            # mission_controller.py (AI -> QAOA -> A* replanning loop)
│   │   ├── quantum/                  # qubo_builder, qaoa_solver, circuit_builder, noise_models,
│   │   │                             # decoder, result_validator, classical_baselines
│   │   ├── routing/                  # astar.py, collision_checker.py, energy_model.py
│   │   ├── schemas/                  # Pydantic request and response schemas
│   │   ├── services/                 # simulation_service.py
│   │   └── simulation/               # drone.py, engine.py
│   ├── alembic/                      # Migrations (e598ad6c4771_initial_schema.py)
│   ├── models/                       # Trained checkpoints (classical_gru.pt, hybrid_qgru.pt, ml_metrics.json)
│   ├── tests/                        # Pytest suite (routing, quantum, ML, API, dynamic replanning)
│   ├── alembic.ini
│   ├── pyproject.toml
│   ├── requirements.txt
│   ├── requirements-dev.txt
│   └── Dockerfile
├── docs/                             # Architecture, DB schema, quantum, AI, API, deployment, experiments, Supabase SQL
├── scripts/                          # generate_dataset.py, train_models.py, seed_database.py
├── docker-compose.yml                # Frontend + Backend + PostgreSQL 16
├── .env.example
└── README.md
```

<img src="https://capsule-render.vercel.app/api?type=rect&color=gradient&customColorList=12,14,20,24&height=3" width="100%" alt="divider"/>

## Setup and Installation

> These steps are written for **Windows PowerShell**.

### Prerequisites

| Tool | Version | Why you need it |
|---|---|---|
| Python | 3.12 | Backend, quantum, and AI code |
| uv | Latest | Fast Python virtual environments |
| Node.js and npm | Recent LTS | Frontend |
| Docker Desktop | Latest | Optional, for Docker Compose |
| Git | Latest | Clone the repository |

### Step 0: Clone the Repository

```powershell
git clone https://github.com/AbdulAzeemHashmi/AeroQ-UAV-Rescue.git
cd AeroQ-UAV-Rescue
```

### Step 1: Environment Configuration and Supabase

Copy `.env.example` to `.env`. You can also create `apps/web/.env.local` for public frontend variables.

```powershell
Copy-Item .env.example .env
```

| Database choice | What to set |
|---|---|
| **Local PostgreSQL (Docker)** | `DATABASE_URL=postgresql+psycopg://aeroq:localpassword@database:5432/aeroq_db` |
| **Supabase** | `SUPABASE_URL`, `SUPABASE_ANON_KEY`, `SUPABASE_SERVICE_ROLE_KEY` in `.env`, and `NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_ANON_KEY` in `apps/web/.env.local` |

To create the schema in Supabase, use one of these two ways:

1. Paste [docs/supabase_schema.sql](docs/supabase_schema.sql) into the **Supabase SQL Editor**.
2. Set `DATABASE_URL` to your Supabase Postgres URI and run `alembic upgrade head`.

> Keep your `SUPABASE_SERVICE_ROLE_KEY` secret. Never commit your `.env` file.

### Step 2: Install Backend Dependencies

```powershell
cd backend
uv venv .venv --python 3.12
uv pip install --python .venv\Scripts\python.exe -r requirements-dev.txt
```

### Step 3: Install Frontend Dependencies

```powershell
cd apps\web
npm install
```

<img src="https://capsule-render.vercel.app/api?type=rect&color=gradient&customColorList=12,14,20,24&height=3" width="100%" alt="divider"/>

## Run the Application

### Option A: Local Development (Recommended on Windows)

**1. Train the AI models** (only if `backend/models/` has no checkpoints):

```powershell
cd backend
.\.venv\Scripts\python.exe -m aeroq.ml.train
```

**2. Apply database migrations and seed sample scenarios:**

```powershell
cd backend
.\.venv\Scripts\alembic.exe upgrade head
.\.venv\Scripts\python.exe -m aeroq.database.seed
```

**3. Start the FastAPI backend** (`http://localhost:8000`, Swagger docs at `/docs`):

```powershell
cd backend
.\.venv\Scripts\uvicorn.exe aeroq.main:app --reload --port 8000
```

**4. Start the Next.js frontend** (`http://localhost:3000`):

```powershell
cd apps\web
npm run dev
```

### Option B: Docker Compose (Frontend + Backend + PostgreSQL 16)

```powershell
docker compose up --build
```

<details>
<summary><b>Useful Docker commands</b></summary>

| Task | Command |
|---|---|
| Stop containers | `docker compose down` |
| View backend logs | `docker compose logs -f backend` |
| Run migrations | `docker compose exec backend alembic upgrade head` |
| Seed sample data | `docker compose exec backend python -m aeroq.database.seed` |
| Run tests | `docker compose exec backend pytest -v` |

</details>

### Local URLs

| Service | URL |
|---|---|
| Frontend | http://localhost:3000 |
| Backend API | http://localhost:8000 |
| Swagger docs | http://localhost:8000/docs |
| Health check | http://localhost:8000/api/health |

<img src="https://capsule-render.vercel.app/api?type=rect&color=gradient&customColorList=12,14,20,24&height=3" width="100%" alt="divider"/>

## Verify the Simulation

### 1. Automated Verification (Pytest and Next.js Build)

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest -v
```

```powershell
cd apps\web
npm run build
```

### 2. End to End Walkthrough (UI)

1. Open `http://localhost:3000/simulations`.
2. Select **Metro Sector 7 Earthquake** and **QAOA Optimizer**, then click **Deploy Swarm**.
3. Watch QAOA assign drones to rescue targets. A* draws obstacle avoiding routes on the OpenStreetMap canvas.
4. Click **Fault** next to any drone in flight to inject a simulated motor degradation fault.
5. On the next simulation tick, the **Hybrid Quantum GRU** detects the bad telemetry and recalls the damaged drone to base. Then **dynamic QAOA + A\* replanning** starts for the rest of the fleet.
6. Explore the other pages:

| Page | What you can see |
|---|---|
| `/quantum-lab` | Circuit histograms and classical benchmarks |
| `/ai-lab` | Model curves and confusion matrix |
| `/history` | Past simulation runs |
| `/analytics` | Charts and CSV or JSON export |

### 3. API Smoke Check (PowerShell)

```powershell
# 1. Check backend, DB, Supabase, Quantum, and AI readiness
Invoke-RestMethod http://localhost:8000/api/health

# 2. Deploy Earthquake simulation with QAOA + A*
$sim = Invoke-RestMethod -Method Post http://localhost:8000/api/simulations -ContentType "application/json" -Body '{"scenario_id":"scn-earthquake-01","assignment_method":"qaoa","auto_dispatch":true}'
$simId = $sim.simulation_id

# 3. Step the simulation forward
Invoke-RestMethod -Method Post "http://localhost:8000/api/simulations/$simId/step"

# 4. Inject a fault on the first assigned drone and step again.
#    This triggers AI detection and replanning.
$droneId = $sim.dispatch.assignments[0].drone_id
Invoke-RestMethod -Method Post "http://localhost:8000/api/simulations/$simId/inject-fault" -ContentType "application/json" -Body "{`"drone_id`":`"$droneId`",`"fault_mode`":`"motor_degradation`"}"
Invoke-RestMethod -Method Post "http://localhost:8000/api/simulations/$simId/step"
```

<img src="https://capsule-render.vercel.app/api?type=rect&color=gradient&customColorList=12,14,20,24&height=3" width="100%" alt="divider"/>

## Main API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/api/health` | Check backend, database, quantum, and AI status |
| `POST` | `/api/simulations` | Create and deploy a new simulation |
| `POST` | `/api/simulations/{id}/step` | Move the simulation one tick forward |
| `POST` | `/api/simulations/{id}/inject-fault` | Inject a simulated drone fault |

For the full list, open the Swagger page at `http://localhost:8000/docs` or read [API Documentation](docs/api-documentation.md).

<img src="https://capsule-render.vercel.app/api?type=rect&color=gradient&customColorList=12,14,20,24&height=3" width="100%" alt="divider"/>

## Troubleshooting

<details>
<summary><b>The AI models are missing</b></summary>

Run the training command again:

```powershell
cd backend
.\.venv\Scripts\python.exe -m aeroq.ml.train
```

</details>

<details>
<summary><b>The database connection fails</b></summary>

- Check `DATABASE_URL` in your `.env` file.
- With Docker, the host name is `database`. Outside Docker, use `localhost`.
- Make sure the PostgreSQL container is running.

</details>

<details>
<summary><b>The frontend cannot reach the backend</b></summary>

- Confirm the backend is running on port 8000.
- Check the API base URL used by `apps/web/lib/api.ts`.
- Check the CORS settings in `backend/aeroq/main.py`.

</details>

<details>
<summary><b>Quantum simulation is slow</b></summary>

QAOA runs on a local simulator, so time grows quickly with the number of qubits. Try a smaller scenario with fewer drones and targets.

</details>

<img src="https://capsule-render.vercel.app/api?type=rect&color=gradient&customColorList=12,14,20,24&height=3" width="100%" alt="divider"/>

## Documentation Index

| Document | Description |
|---|---|
| [System Architecture](docs/architecture.md) | How all parts connect |
| [Implementation Plan and Checklist](docs/implementation-plan.md) | Build plan and progress |
| [Database Schema and ER Diagram](docs/database-schema.md) | Tables and relations |
| [Supabase PostgreSQL Schema](docs/supabase_schema.sql) | SQL to paste into Supabase |
| [Quantum QUBO and QAOA Formulation](docs/quantum-formulation.md) | The math behind assignment |
| [AI and Hybrid Quantum Deep Learning](docs/ai-models.md) | GRU and Hybrid QGRU details |
| [Experimental Benchmarks](docs/experiments.md) | Results and comparisons |
| [API Documentation](docs/api-documentation.md) | All endpoints |
| [Deployment Guide](docs/deployment.md) | Docker and Vercel deployment |

<img src="https://capsule-render.vercel.app/api?type=rect&color=gradient&customColorList=12,14,20,24&height=3" width="100%" alt="divider"/>

## Roadmap

- [x] QAOA based drone to target assignment
- [x] Risk aware A* routing
- [x] Classical GRU and Hybrid Quantum GRU fault detection
- [x] Dynamic replanning after a fault
- [x] Next.js command center with live map
- [ ] Larger scenarios and more fault types
- [ ] More noise model experiments
- [ ] Extra benchmark charts in Analytics
- [ ] Cloud deployment guide with screenshots

<img src="https://capsule-render.vercel.app/api?type=rect&color=gradient&customColorList=12,14,20,24&height=3" width="100%" alt="divider"/>

## Contributing

Contributions are welcome.

1. Fork the repository.
2. Create a new branch: `git checkout -b feature/my-feature`
3. Make your changes and run the tests with `pytest -v`.
4. Commit and push your branch.
5. Open a Pull Request and explain what you changed.

## Author

**Abdul Azeem Hashmi**

[![GitHub](https://img.shields.io/badge/GitHub-AbdulAzeemHashmi-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/AbdulAzeemHashmi)

<div align="center">

<br/>

If you like this project, please give it a star on GitHub.

<img src="https://capsule-render.vercel.app/api?type=waving&color=gradient&customColorList=12,14,20,24&height=140&section=footer" alt="footer" width="100%"/>

</div>