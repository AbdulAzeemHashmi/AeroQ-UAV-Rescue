# AeroQ System Architecture

## 1. Overview

**AeroQ** (Quantum-AI Autonomous UAV Swarm for Dynamic Disaster Search and Rescue) is a research-oriented simulation platform that integrates:

1. **Quantum Mission Optimization (Qiskit + Qiskit Aer):** Formulates drone-to-target rescue assignment as a Quadratic Unconstrained Binary Optimization (QUBO) problem solved via QAOA and benchmarked against exact enumeration, greedy, and simulated annealing baselines.
2. **Hybrid Quantum-Classical AI Health Prediction (PyTorch + PennyLane):** Predicts UAV operational health (`Normal`, `Degraded`, `Critical`) from multivariate telemetry sequences using a GRU encoder coupled with a PennyLane Variational Quantum Circuit (`TorchLayer`), compared against a classical GRU baseline.
3. **Classical Intelligent Route Planning (A*):** Computes obstacle-aware, no-fly-zone-avoiding, risk-weighted 2D/geographical paths with energy and battery-reserve feasibility checks.
4. **Dynamic Simulation Engine & Mission Controller:** Simulates UAV kinematics, battery drain, telemetry generation, and fault injection; detects degraded/critical drones via the AI model and triggers quantum/classical mission reassignment + A* replanning.
5. **Aerospace Command & Control Frontend (Next.js + React Leaflet):** Interactive geospatial map, live simulation controls, Quantum Laboratory, AI Health Laboratory, and Analytics.

> **Scope Disclaimer:** AeroQ is a software-based simulation and research prototype. It does not control real aircraft, and all telemetry, faults, and environmental conditions are simulated. Quantum results come from local Qiskit Aer / PennyLane simulators (noiseless or noisy), not physical quantum hardware.

## 2. High-Level Architecture

```
+-------------------------------------------------------------------+
|                     Next.js 15 Frontend (apps/web)                |
|  - Command Center Dashboard    - Live Simulation (React Leaflet)  |
|  - Scenario Builder & Fleet    - Quantum Lab & AI Health Lab      |
|  - Performance Analytics (ECharts / Recharts)                     |
+---------------------------------+---------------------------------+
                                  | HTTP / REST + Polling (NEXT_PUBLIC_API_URL)
                                  v
+-------------------------------------------------------------------+
|                   FastAPI Backend (backend/aeroq)                 |
|  API Layer: health, scenarios, drones, simulations, quantum,      |
|             ai, routing, analytics                                |
+---------------------------------+---------------------------------+
                                  |
                                  v
+-------------------------------------------------------------------+
|                      Service & Orchestration                      |
|  - ScenarioService      - SimulationService                       |
|  - QuantumService       - AIService         - MissionController   |
+------+------------------+------------------+---------------+------+
       |                  |                  |               |
       v                  v                  v               v
+-------------+   +---------------+   +------------+   +------------+
|  Quantum    |   |  AI / ML      |   | Simulation |   | Routing    |
|  (Qiskit +  |   |  (PyTorch +   |   | Engine     |   | (A* +      |
|   Aer)      |   |   PennyLane)  |   |            |   |  Energy)   |
+-------------+   +---------------+   +------------+   +------------+
       |                  |                  |               |
       +------------------+--------+---------+---------------+
                                   |
                                   v
+-------------------------------------------------------------------+
|              PostgreSQL 16 (SQLAlchemy 2.x + Alembic)             |
|  scenarios, drones, rescue_targets, missions, simulations,        |
|  telemetry (JSONB), quantum_results, ai_predictions, events       |
+-------------------------------------------------------------------+
```

## 3. Architectural Decisions & Trade-offs

| Decision | Choice | Rationale & Trade-off |
|---|---|---|
| **Monorepo Layout** | `apps/web` + `backend/` | Clean separation of Next.js frontend and Python scientific backend; allows independent Vercel frontend deployment and Docker Compose local orchestration. |
| **Quantum Stack** | Qiskit 2.x + `qiskit-aer` + `qiskit-algorithms` + `qiskit-optimization` | Uses V2 primitives (`StatevectorSampler` / `AerSampler`) and `QuadraticProgram` -> Ising conversion. Avoids deprecated Qiskit 0.x `QuantumInstance` APIs. |
| **Hybrid QML Stack** | PyTorch + PennyLane (`qml.qnn.TorchLayer`) | Native `diff_method="backprop"` with `default.qubit` enables fast end-to-end gradient training on CPU without requiring GPU or paid cloud QPUs. |
| **Communication Pattern** | REST + short-interval HTTP polling | Compatible with both local FastAPI and serverless/stateless deployments (no persistent WebSocket requirement). |
| **Database** | PostgreSQL 16 (Docker local) + JSONB | Strongly typed relational schema for entities with JSONB flexibility for sensor payloads, QAOA configs, and event metadata. No-cost, no-credit-card local setup. |
| **Deployment Strategy** | Full stack via Docker Compose locally; Frontend on Vercel Hobby | PyTorch + Qiskit + Aer + PennyLane exceeds standard 500 MB Vercel Python function limits and requires persistent simulation state; Vercel hosts the frontend with clear disclosure and optional lightweight demo fallback. |
