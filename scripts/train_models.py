"""CLI script to train Classical GRU and Hybrid Quantum GRU models."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from aeroq.ml.train import train_and_save_all


def main() -> None:
    summary = train_and_save_all(num_episodes=180, epochs=12, seed=42)
    print("Training complete.")
    print("Classical GRU:", summary["classical_gru"]["accuracy"], summary["classical_gru"]["f1_macro"])
    print("Hybrid QGRU:", summary["hybrid_quantum_gru"]["accuracy"], summary["hybrid_quantum_gru"]["f1_macro"])


if __name__ == "__main__":
    main()
