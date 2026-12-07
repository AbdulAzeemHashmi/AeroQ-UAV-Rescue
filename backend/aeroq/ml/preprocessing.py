"""Episode-grouped splitting and feature normalization for telemetry sequences."""

from dataclasses import dataclass
import numpy as np
from sklearn.preprocessing import StandardScaler

from aeroq.ml.dataset_generator import TelemetryDataset


@dataclass
class SplitData:
    X_train: np.ndarray
    y_train: np.ndarray
    X_val: np.ndarray
    y_val: np.ndarray
    X_test: np.ndarray
    y_test: np.ndarray
    mean: np.ndarray
    scale: np.ndarray


def split_and_scale_by_episode(
    dataset: TelemetryDataset,
    train_ratio: float = 0.7,
    val_ratio: float = 0.15,
    seed: int = 42,
) -> SplitData:
    """Split dataset strictly by episode_id to prevent sequence leakage."""
    unique_eps = np.unique(dataset.episode_ids)
    rng = np.random.default_rng(seed)
    shuffled_eps = rng.permutation(unique_eps)

    n_eps = len(shuffled_eps)
    n_train = max(1, int(n_eps * train_ratio))
    n_val = max(1, int(n_eps * val_ratio))

    train_eps = set(shuffled_eps[:n_train].tolist())
    val_eps = set(shuffled_eps[n_train : n_train + n_val].tolist())
    test_eps = set(shuffled_eps[n_train + n_val :].tolist())

    train_mask = np.isin(dataset.episode_ids, list(train_eps))
    val_mask = np.isin(dataset.episode_ids, list(val_eps))
    test_mask = np.isin(dataset.episode_ids, list(test_eps))

    X_train, y_train = dataset.X[train_mask], dataset.y[train_mask]
    X_val, y_val = dataset.X[val_mask], dataset.y[val_mask]
    X_test, y_test = dataset.X[test_mask], dataset.y[test_mask]

    n_features = X_train.shape[-1]
    scaler = StandardScaler()
    scaler.fit(X_train.reshape(-1, n_features))

    def _transform(arr: np.ndarray) -> np.ndarray:
        shape = arr.shape
        return scaler.transform(arr.reshape(-1, n_features)).reshape(shape).astype(np.float32)

    return SplitData(
        X_train=_transform(X_train),
        y_train=y_train,
        X_val=_transform(X_val),
        y_val=y_val,
        X_test=_transform(X_test),
        y_test=y_test,
        mean=scaler.mean_.astype(np.float32),
        scale=scaler.scale_.astype(np.float32),
    )
