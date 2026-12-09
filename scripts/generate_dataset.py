"""CLI script to generate and inspect the deterministic synthetic UAV telemetry dataset."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from aeroq.ml.dataset_generator import CLASS_NAMES, FEATURE_NAMES, generate_synthetic_telemetry
from aeroq.ml.preprocessing import split_and_scale_by_episode


def main() -> None:
    ds = generate_synthetic_telemetry(num_episodes=180, seq_len=20, seed=42)
    split = split_and_scale_by_episode(ds, seed=42)
    print(f"Generated {len(ds.X)} sequences ({ds.X.shape[1]}x{ds.X.shape[2]}), features={FEATURE_NAMES}")
    print(f"Classes={CLASS_NAMES}")
    print(
        f"Episode-grouped split -> train={len(split.X_train)}, "
        f"val={len(split.X_val)}, test={len(split.X_test)}"
    )


if __name__ == "__main__":
    main()
