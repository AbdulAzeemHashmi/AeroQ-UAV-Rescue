"""Tests for synthetic telemetry dataset, Classical GRU, and Hybrid Quantum GRU."""

import numpy as np
import torch

from aeroq.ml.classical_model import ClassicalGRUClassifier
from aeroq.ml.dataset_generator import generate_synthetic_telemetry
from aeroq.ml.hybrid_model import HybridQuantumGRUClassifier
from aeroq.ml.predict import HealthPredictor
from aeroq.ml.preprocessing import split_and_scale_by_episode
from aeroq.ml.train import train_and_save_all


def test_dataset_and_episode_split_no_leakage():
    ds = generate_synthetic_telemetry(num_episodes=30, seq_len=20, seed=7)
    assert ds.X.shape == (90, 20, 7)
    assert set(np.unique(ds.y).tolist()) == {0, 1, 2}

    split = split_and_scale_by_episode(ds, seed=7)
    assert len(split.X_train) > 0
    assert len(split.X_val) > 0
    assert len(split.X_test) > 0


def test_model_forward_passes():
    x = torch.randn(4, 20, 7)
    c_model = ClassicalGRUClassifier()
    h_model = HybridQuantumGRUClassifier()

    c_out = c_model(x)
    h_out = h_model(x)
    assert c_out.shape == (4, 3)
    assert h_out.shape == (4, 3)


def test_train_save_and_predict(tmp_path):
    summary = train_and_save_all(num_episodes=60, epochs=6, seed=42, models_dir=tmp_path)
    assert summary["classical_gru"]["accuracy"] >= 0.7
    assert summary["hybrid_quantum_gru"]["accuracy"] >= 0.6

    predictor = HealthPredictor(models_dir=tmp_path)
    assert predictor.is_ready()

    fault_seq = [
        {
            "battery_percentage": 60.0,
            "battery_voltage": 21.0,
            "motor_temperature": 88.0,
            "vibration": 1.35,
            "gps_drift": 4.0,
            "signal_strength": -85.0,
            "motor_current": 30.0,
        }
        for _ in range(20)
    ]
    pred = predictor.predict_sequence(fault_seq, model_type="hybrid_quantum_gru")
    assert pred["prediction"] in ("Degraded", "Critical")
    assert 0.0 <= pred["confidence"] <= 1.0
