"""FastAPI application entrypoint for AeroQ."""

import os

os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from aeroq.api import ai, analytics, drones, health, quantum, routing, scenarios, simulations
from aeroq.core.config import get_settings
from aeroq.core.logging import configure_logging
from aeroq.database.seed import seed_database


@asynccontextmanager
async def lifespan(_app: FastAPI):
    settings = get_settings()
    configure_logging(settings.log_level)
    # Ensure database tables exist and sample scenarios are seeded idempotently
    try:
        seed_database()
    except Exception:
        # Allow app startup even if DB is temporarily unavailable; /api/health reports status
        pass
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="AeroQ API",
        description="Quantum-AI Autonomous UAV Swarm for Dynamic Disaster Search and Rescue",
        version="1.0.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(health.router)
    app.include_router(scenarios.router)
    app.include_router(drones.router)
    app.include_router(simulations.router)
    app.include_router(quantum.router)
    app.include_router(ai.router)
    app.include_router(routing.router)
    app.include_router(analytics.router)
    return app


app = create_app()
