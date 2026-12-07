"""Model evaluation metrics and inference latency benchmarking."""

import time
from typing import Any
import numpy as np
from sklearn.metrics import accuracy_score, confusion_matrix, precision_recall_fscore_support
import torch
import torch.nn as nn


def evaluate_classifier(model: nn.Module, X_test: np.ndarray, y_test: np.ndarray) -> dict[str, Any]:
    """Evaluate a PyTorch classifier on held-out test sequences."""
    model.eval()
    x_tensor = torch.tensor(X_test, dtype=torch.float32)

    t0 = time.perf_counter()
    with torch.no_grad():
        logits = model(x_tensor)
        probs = torch.softmax(logits, dim=-1).numpy()
        preds = np.argmax(probs, axis=-1)
    total_infer_ms = (time.perf_counter() - t0) * 1000.0
    per_sample_ms = total_infer_ms / max(1, len(X_test))

    acc = float(accuracy_score(y_test, preds))
    prec, rec, f1, _ = precision_recall_fscore_support(
        y_test, preds, average="macro", zero_division=0
    )
    cm = confusion_matrix(y_test, preds, labels=[0, 1, 2]).tolist()

    return {
        "accuracy": round(acc, 4),
        "precision_macro": round(float(prec), 4),
        "recall_macro": round(float(rec), 4),
        "f1_macro": round(float(f1), 4),
        "confusion_matrix": cm,
        "inference_ms_per_sample": round(per_sample_ms, 4),
        "test_samples": int(len(y_test)),
    }
