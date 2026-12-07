"""Health check endpoint verifying DB, Quantum, and AI availability."""

from fastapi import APIRouter

from aeroq.database.connection import check_database_health
from aeroq.ml.predict import HealthPredictor

router = APIRouter(prefix="/api/health", tags=["Health"])


def _check_quantum_available() -> bool:
    try:
        import qiskit  # noqa: F401
        import qiskit_aer  # noqa: F401
        import qiskit_algorithms  # noqa: F401
        import pennylane  # noqa: F401

        return True
    except Exception:
        return False


@router.get("")
def get_health() -> dict:
    db_ok = check_database_health()
    quantum_ok = _check_quantum_available()
    ai_ready = HealthPredictor().is_ready()
    return {
        "status": "ok" if db_ok else "degraded",
        "database": "connected" if db_ok else "unavailable",
        "quantum_module": "available" if quantum_ok else "unavailable",
        "ai_models": "ready" if ai_ready else "untrained",
        "simulation_disclaimer": "Research simulation prototype. Not certified for real aircraft.",
    }
