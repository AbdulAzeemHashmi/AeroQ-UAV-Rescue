"""AI & Hybrid Quantum Deep Learning endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from aeroq.core.exceptions import ModelNotReadyError
from aeroq.database.connection import get_db
from aeroq.database.models import AIPrediction
from aeroq.database.repositories import AIPredictionRepository
from aeroq.ml.predict import HealthPredictor
from aeroq.ml.train import train_and_save_all
from aeroq.schemas.simulations import AIPredictRequest, AITrainRequest

router = APIRouter(prefix="/api/ai", tags=["AI"])


@router.post("/train")
def train_ai_models(payload: AITrainRequest) -> dict:
    """Explicitly trigger training of Classical GRU and Hybrid Quantum GRU."""
    return train_and_save_all(
        num_episodes=payload.num_episodes,
        epochs=payload.epochs,
        seed=payload.seed,
    )


@router.post("/predict")
def predict_drone_health(payload: AIPredictRequest, db: Session = Depends(get_db)) -> dict:
    predictor = HealthPredictor()
    try:
        res = predictor.predict_sequence(
            payload.telemetry_sequence, model_type=payload.model_type
        )
    except ModelNotReadyError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    if payload.drone_id:
        try:
            AIPredictionRepository(db).create(
                AIPrediction(
                    drone_id=payload.drone_id,
                    model_name=res["model_name"],
                    prediction=res["prediction"],
                    confidence=res["confidence"],
                    prediction_probabilities=res["probabilities"],
                )
            )
        except Exception:
            db.rollback()
    return res


@router.get("/models")
def list_models() -> dict:
    predictor = HealthPredictor()
    return {
        "ready": predictor.is_ready(),
        "models": [
            {
                "id": "classical_gru",
                "name": "Classical GRU Classifier",
                "framework": "PyTorch",
                "description": "LayerNorm -> GRU(7->32) -> MLP -> 3 health classes",
            },
            {
                "id": "hybrid_quantum_gru",
                "name": "Hybrid Quantum GRU Classifier",
                "framework": "PyTorch + PennyLane (4-qubit TorchLayer)",
                "description": "LayerNorm -> GRU(7->32) -> Linear(32->4) -> VQC(4 qubits, 2 layers) -> Linear(4->3)",
            },
        ],
    }


@router.get("/metrics")
def get_model_metrics() -> dict:
    metrics = HealthPredictor().get_metrics()
    if not metrics:
        return {"ready": False, "message": "Models have not been trained yet."}
    return {"ready": True, **metrics}
