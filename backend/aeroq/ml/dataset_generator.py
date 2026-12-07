"""Deterministic synthetic UAV telemetry sequence generator.

NOTE: All generated telemetry is synthetic/simulated for research and prototyping.
"""

from dataclasses import dataclass
import numpy as np


FEATURE_NAMES = [
    "battery_percentage",
    "battery_voltage",
    "motor_temperature",
    "vibration",
    "gps_drift",
    "signal_strength",
    "motor_current",
]
CLASS_NAMES = ["Normal", "Degraded", "Critical"]


@dataclass
class TelemetryDataset:
    X: np.ndarray  # shape: (N, seq_len, num_features)
    y: np.ndarray  # shape: (N,)
    episode_ids: np.ndarray  # shape: (N,)


def generate_synthetic_telemetry(
    num_episodes: int = 180,
    seq_len: int = 20,
    seed: int = 42,
) -> TelemetryDataset:
    """Generate multivariate UAV telemetry sequences grouped by flight episode.

    Each episode simulates a flight trajectory under one of three regimes:
    - 0 (Normal): nominal temperature (42-55C), low vibration (0.12-0.25), strong RF.
    - 1 (Degraded): bearing wear / overheating (65-78C), elevated vibration (0.55-0.95), mild RF drop.
    - 2 (Critical): severe thermal/mechanical fault (>82C), high vibration (>1.1), GPS drift & RF loss.
    """
    rng = np.random.default_rng(seed)
    sequences: list[np.ndarray] = []
    labels: list[int] = []
    episodes: list[int] = []

    # Balanced class distribution across episodes
    for ep in range(num_episodes):
        label = ep % 3
        n_windows = 3  # 3 non-overlapping/shifted windows per episode
        for w in range(n_windows):
            t = np.linspace(0.0, 1.0, seq_len)
            batt = np.clip(95.0 - (w * 12.0 + t * 10.0) + rng.normal(0, 0.8, seq_len), 10.0, 100.0)
            volt = 18.6 + (batt / 100.0) * 4.6 + rng.normal(0, 0.05, seq_len)

            if label == 0:
                temp = 46.0 + 4.0 * t + rng.normal(0, 1.5, seq_len)
                vib = 0.18 + 0.03 * t + rng.normal(0, 0.03, seq_len)
                drift = 0.45 + rng.normal(0, 0.12, seq_len)
                sig = -57.0 + rng.normal(0, 2.2, seq_len)
                curr = 15.0 + rng.normal(0, 0.8, seq_len)
            elif label == 1:
                temp = 66.0 + 9.0 * t + rng.normal(0, 2.0, seq_len)
                vib = 0.65 + 0.22 * t + rng.normal(0, 0.06, seq_len)
                drift = 1.15 + 0.3 * t + rng.normal(0, 0.2, seq_len)
                sig = -67.0 - 3.0 * t + rng.normal(0, 2.5, seq_len)
                curr = 22.0 + 2.0 * t + rng.normal(0, 1.0, seq_len)
            else:
                temp = 83.0 + 12.0 * t + rng.normal(0, 2.5, seq_len)
                vib = 1.15 + 0.35 * t + rng.normal(0, 0.09, seq_len)
                drift = 3.4 + 1.2 * t + rng.normal(0, 0.35, seq_len)
                sig = -80.0 - 6.0 * t + rng.normal(0, 3.0, seq_len)
                curr = 27.5 + 3.0 * t + rng.normal(0, 1.3, seq_len)

            seq = np.stack(
                [
                    batt,
                    volt,
                    temp,
                    np.clip(vib, 0.02, 3.0),
                    np.clip(drift, 0.05, 10.0),
                    np.clip(sig, -100.0, -30.0),
                    np.clip(curr, 1.0, 45.0),
                ],
                axis=1,
            ).astype(np.float32)

            sequences.append(seq)
            labels.append(label)
            episodes.append(ep)

    return TelemetryDataset(
        X=np.asarray(sequences, dtype=np.float32),
        y=np.asarray(labels, dtype=np.int64),
        episode_ids=np.asarray(episodes, dtype=np.int64),
    )
