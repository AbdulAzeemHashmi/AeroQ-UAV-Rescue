"""Inference service for trained Classical GRU and Hybrid Quantum GRU models."""

import json
from pathlib import Path
from typing import Any
import numpy as np
import torch

from aeroq.core.config import get_settings
from aeroq.core.exceptions import ModelNotReadyError
from aeroq.ml.classical_model import ClassicalGRUClassifier
from aeroq.ml.dataset_generator import CLASS_NAMES, FEATURE_NAMES
from aeroq.ml.hybrid_model import HybridQuantumGRUClassifier


class HealthPredictor:
    """Loads saved PyTorch/PennyLane checkpoints and runs sequence inference."""

    def __init__(self, models_dir: Path | None = None) -> None:
        self.models_dir = models_dir or get_settings().models_dir
        self._classical: ClassicalGRUClassifier | None = None
        self._hybrid: HybridQuantumGRUClassifier | None = None
        self._mean: np.ndarray | None = None
        self._scale: np.ndarray | None = None

    def is_ready(self) -> bool:
        return (
            (self.models_dir / "classical_gru.pt").exists()
            and (self.models_dir / "hybrid_qgru.pt").exists()
        )

    def _load(self, model_type: str) -> tuple[torch.nn.Module, np.ndarray, np.ndarray]:
        if model_type == "classical_gru":
            ckpt_path = self.models_dir / "classical_gru.pt"
            if not ckpt_path.exists():
                raise ModelNotReadyError("Classical GRU checkpoint not found. Run training first.")
            ckpt = torch.load(ckpt_path, map_location="cpu", weights_only=False)
            if self._classical is None:
                m = ClassicalGRUClassifier(input_size=len(FEATURE_NAMES), hidden_size=32, num_classes=3)
                m.load_state_dict(ckpt["state_dict"])
                m.eval()
                self._classical = m
            mean = np.asarray(ckpt["mean"], dtype=np.float32)
            scale = np.asarray(ckpt["scale"], dtype=np.float32)
            return self._classical, mean, scale

        ckpt_path = self.models_dir / "hybrid_qgru.pt"
        if not ckpt_path.exists():
            raise ModelNotReadyError("Hybrid Quantum GRU checkpoint not found. Run training first.")
        ckpt = torch.load(ckpt_path, map_location="cpu", weights_only=False)
        if self._hybrid is None:
            m = HybridQuantumGRUClassifier(
                input_size=len(FEATURE_NAMES), hidden_size=32, n_qubits=4, n_qlayers=2, num_classes=3
            )
            m.load_state_dict(ckpt["state_dict"])
            m.eval()
            self._hybrid = m
        mean = np.asarray(ckpt["mean"], dtype=np.float32)
        scale = np.asarray(ckpt["scale"], dtype=np.float32)
        return self._hybrid, mean, scale

    def predict_sequence(
        self,
        telemetry_frames: list[dict[str, float]],
        model_type: str = "hybrid_quantum_gru",
    ) -> dict[str, Any]:
        """Predict drone health from a list of telemetry dicts."""
        if not telemetry_frames:
            raise ValueError("Telemetry sequence cannot be empty.")

        # Pad or slice to length 20
        frames = telemetry_frames[-20:]
        while len(frames) < 20:
            frames.insert(0, frames[0])

        arr = np.array(
            [[float(f.get(feat, 0.0)) for feat in FEATURE_NAMES] for f in frames],
            dtype=np.float32,
        )
        model, mean, scale = self._load(
            "classical_gru" if model_type == "classical_gru" else "hybrid_quantum_gru"
        )
        norm_arr = (arr - mean) / np.where(scale == 0, 1.0, scale)
        x_tensor = torch.tensor(norm_arr[None, :, :], dtype=torch.float32)

        with torch.no_grad():
            logits = model(x_tensor)
            probs = torch.softmax(logits, dim=-1).squeeze(0).numpy()

        pred_idx = int(np.argmax(probs))
        return {
            "model_name": model_type,
            "prediction": CLASS_NAMES[pred_idx],
            "confidence": round(float(probs[pred_idx]), 4),
            "probabilities": {
                CLASS_NAMES[i]: round(float(probs[i]), 4) for i in range(len(CLASS_NAMES))
            },
            "simulated_data": True,
        }

    def get_metrics(self) -> dict[str, Any] | None:
        metrics_path = self.models_dir / "ml_metrics.json"
        if not metrics_path.exists():
            return None
        return json.loads(metrics_path.read_text(encoding="utf-8"))
