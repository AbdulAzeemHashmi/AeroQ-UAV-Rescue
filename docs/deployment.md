# AeroQ Deployment & Zero-Cost Infrastructure Guide

## 1. Zero-Cost Policy

AeroQ is engineered to run 100% free with **no credit card required**:
- **Local Full-Stack (Recommended):** Docker Compose (`frontend` + `backend` + `database` PostgreSQL 16) or local Python `.venv` + Node.js.
- **Public Frontend:** Vercel Hobby plan (`$0/month`, no credit card).
- **Optional Cloud DB:** Supabase Free tier (`$0/month`, no credit card; pauses after 7 days of inactivity).

## 2. Vercel Python Function Analysis

- Standard Vercel Python serverless functions have a **500 MB** uncompressed bundle limit (or up to 5 GB with `VERCEL_SUPPORT_LARGE_FUNCTIONS=1`), 2 GB RAM, and 300s max duration on Hobby.
- Combined `torch` + `qiskit` + `qiskit-aer` + `pennylane` + `scipy` + `numpy` + `pandas` + `scikit-learn` exceeds 500 MB and relies on stateful simulation ticks.
- **Strategy:**
  - Keep the complete Python FastAPI + Quantum + AI + PostgreSQL backend runnable locally via `docker compose up --build` (and local `uvicorn`).
  - Configure `apps/web` for clean Vercel Hobby deployment (`NEXT_PUBLIC_API_URL` points to a deployed backend URL when available, or gracefully discloses local-backend requirement / interactive preview mode without fabricating quantum/AI results).
  - Separate `backend/requirements.txt` (runtime API + inference + Qiskit) from `backend/requirements-dev.txt` (pytest, jupyter, matplotlib).
