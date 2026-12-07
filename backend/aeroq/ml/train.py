"""Training pipeline for Classical GRU and Hybrid Quantum GRU models."""

import json
from pathlib import Path
import time
from typing import Any
import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset

from aeroq.core.config import get_settings
from aeroq.ml.classical_model import ClassicalGRUClassifier
from aeroq.ml.dataset_generator import CLASS_NAMES, FEATURE_NAMES, generate_synthetic_telemetry
from aeroq.ml.evaluate import evaluate_classifier
from aeroq.ml.hybrid_model import HybridQuantumGRUClassifier
from aeroq.ml.preprocessing import split_and_scale_by_episode


def _train_single_model(
    model: nn.Module,
    X_train: np.ndarray,
    y_train: np.ndarray,
    X_val: np.ndarray,
    y_val: np.ndarray,
    epochs: int = 12,
    batch_size: int = 32,
    lr: float = 3e-3,
) -> dict[str, Any]:
    t0 = time.perf_counter()
    train_ds = TensorDataset(
        torch.tensor(X_train, dtype=torch.float32),
        torch.tensor(y_train, dtype=torch.long),
    )
    loader = DataLoader(train_ds, batch_size=batch_size, shuffle=True)

    # Class weighting for robustness against imbalance
    counts = np.bincount(y_train, minlength=3).astype(np.float32)
    weights = counts.sum() / np.maximum(1.0, counts * 3.0)
    criterion = nn.CrossEntropyLoss(weight=torch.tensor(weights, dtype=torch.float32))
    optimizer = torch.optim.Adam(model.parameters(), lr=lr)

    history: list[dict[str, float]] = []
    for epoch in range(1, epochs + 1):
        model.train()
        total_loss = 0.0
        for xb, yb in loader:
            optimizer.zero_grad()
            out = model(xb)
            loss = criterion(out, yb)
            loss.backward()
            optimizer.step()
            total_loss += float(loss.item()) * len(xb)

        model.eval()
        with torch.no_grad():
            val_logits = model(torch.tensor(X_val, dtype=torch.float32))
            val_loss = float(criterion(val_logits, torch.tensor(y_val, dtype=torch.long)).item())
            val_acc = float((val_logits.argmax(dim=-1).numpy() == y_val).mean())

        history.append(
            {
                "epoch": epoch,
                "train_loss": round(total_loss / max(1, len(X_train)), 4),
                "val_loss": round(val_loss, 4),
                "val_accuracy": round(val_acc, 4),
            }
        )

    return {
        "training_time_s": round(time.perf_counter() - t0, 3),
        "history": history,
        "param_count": sum(p.numel() for p in model.parameters() if p.requires_grad),
    }


def train_and_save_all(
    num_episodes: int = 180,
    epochs: int = 12,
    seed: int = 42,
    models_dir: Path | None = None,
) -> dict[str, Any]:
    """Generate synthetic dataset, train both models, save checkpoints & metrics."""
    torch.manual_seed(seed)
    np.random.seed(seed)

    out_dir = models_dir or get_settings().models_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    dataset = generate_synthetic_telemetry(num_episodes=num_episodes, seq_len=20, seed=seed)
    split = split_and_scale_by_episode(dataset, seed=seed)

    classical_model = ClassicalGRUClassifier(input_size=len(FEATURE_NAMES), hidden_size=32, num_classes=3)
    c_train_info = _train_single_model(
        classical_model, split.X_train, split.y_train, split.X_val, split.y_val, epochs=epochs
    )
    c_eval = evaluate_classifier(classical_model, split.X_test, split.y_test)

    hybrid_model = HybridQuantumGRUClassifier(
        input_size=len(FEATURE_NAMES), hidden_size=32, n_qubits=4, n_qlayers=2, num_classes=3
    )
    h_train_info = _train_single_model(
        hybrid_model, split.X_train, split.y_train, split.X_val, split.y_val, epochs=epochs
    )
    h_eval = evaluate_classifier(hybrid_model, split.X_test, split.y_test)

    torch.save(
        {
            "state_dict": classical_model.state_dict(),
            "mean": split.mean.tolist(),
            "scale": split.scale.tolist(),
        },
        out_dir / "classical_gru.pt",
    )
    torch.save(
        {
            "state_dict": hybrid_model.state_dict(),
            "mean": split.mean.tolist(),
            "scale": split.scale.tolist(),
        },
        out_dir / "hybrid_qgru.pt",
    )

    summary = {
        "dataset": {
            "source": "Synthetic deterministic UAV telemetry generator (simulated)",
            "num_episodes": num_episodes,
            "total_sequences": int(len(dataset.X)),
            "train_sequences": int(len(split.X_train)),
            "val_sequences": int(len(split.X_val)),
            "test_sequences": int(len(split.X_test)),
            "sequence_length": 20,
            "features": FEATURE_NAMES,
            "classes": CLASS_NAMES,
        },
        "classical_gru": {
            "model_name": "Classical GRU",
            "architecture": "LayerNorm -> GRU(7->32) -> Linear(32->16) -> ReLU -> Linear(16->3)",
            **c_train_info,
            **c_eval,
        },
        "hybrid_quantum_gru": {
            "model_name": "Hybrid Quantum GRU",
            "architecture": "LayerNorm -> GRU(7->32) -> Linear(32->4) -> pi*Tanh -> 4-Qubit PennyLane VQC -> Linear(4->3)",
            "n_qubits": 4,
            "n_qlayers": 2,
            **h_train_info,
            **h_eval,
        },
    }

    (out_dir / "ml_metrics.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


if __name__ == "__main__":
    res = train_and_save_all()
    print("Classical GRU F1:", res["classical_gru"]["f1_macro"])
    print("Hybrid QGRU F1:", res["hybrid_quantum_gru"]["f1_macro"])
