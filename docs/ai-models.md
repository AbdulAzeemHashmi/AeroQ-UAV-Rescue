# AI & Hybrid Quantum Deep Learning Models

## 1. Problem Formulation

Predict UAV operational health state from multivariate telemetry sequences of length $T = 20$ timesteps and $F = 7$ features:
1. `battery_percentage` (%)
2. `battery_voltage` (V)
3. `motor_temperature` (°C)
4. `vibration` (m/s² RMS)
5. `gps_drift` (m)
6. `signal_strength` (dBm normalized)
7. `motor_current` (A)

Classes:
- `0`: **Normal**
- `1`: **Degraded** (elevated temperature/vibration or signal/GPS degradation)
- `2`: **Critical** (imminent motor/power/comms failure risk)

## 2. Synthetic Telemetry Dataset

Because real UAV disaster-flight failure datasets are not available, AeroQ includes a transparent, deterministic synthetic sequence generator (`ml/dataset_generator.py`):
- Generates flight episodes grouped by `scenario_id` / `episode_id` so train/val/test splits are **strictly grouped by episode** (zero sequence-overlap leakage).
- Injects realistic physical trends: gradual battery discharge, thermal rise under load, Gaussian sensor noise, and scripted fault trajectories (motor bearing wear, overheating, ESC voltage sag, RF interference).
- All outputs are explicitly labeled as **simulated/synthetic**.

## 3. Model Architectures

### Model A: Classical GRU (`ml/classical_model.py`)
- Input `(batch, 20, 7)` -> `LayerNorm` -> `GRU(input_size=7, hidden_size=32, num_layers=1, batch_first=True)` -> final hidden state -> `Linear(32, 16)` + `ReLU` + `Dropout(0.1)` -> `Linear(16, 3)` logits.

### Model B: Hybrid Quantum GRU (`ml/hybrid_model.py`)
- Input `(batch, 20, 7)` -> `LayerNorm` -> `GRU(input_size=7, hidden_size=32, batch_first=True)` -> `Linear(32, 4)` + `Tanh` (scales angles to $[-\pi, \pi]$ via $\pi \cdot \tanh(\cdot)$) -> **4-Qubit PennyLane VQC (`TorchLayer`)** -> `Linear(4, 3)` logits.
- **Variational Quantum Circuit (`ml/quantum_layer.py`):**
  - Device: `qml.device("default.qubit", wires=4)`
  - Encoding: `qml.AngleEmbedding(inputs, wires=range(4), rotation="Y")`
  - Variational Ansatz: `qml.StronglyEntanglingLayers(weights, wires=range(4))` with `n_layers=2` (24 trainable quantum parameters)
  - Measurement: `[qml.expval(qml.PauliZ(i)) for i in range(4)]`
  - Differentiation: `interface="torch", diff_method="backprop"`

## 4. Evaluation Metrics

Both models are trained with class-weighted `CrossEntropyLoss` and `Adam`, saved to `models/`, and evaluated on the held-out test episodes using:
- Accuracy, Macro Precision, Macro Recall, Macro F1-Score
- Confusion Matrix
- Training Time (s) and Inference Latency (ms/sample)
