# AeroQ Experimental Benchmarks & Evaluation

> **Scope Notice:** All experiments below were executed locally on CPU simulators (`qiskit_statevector_sampler`, `qiskit_aer_noisy_simulator`, PennyLane `default.qubit`) using synthetic/simulated scenario data.

## 1. Quantum Mission Optimization Benchmark (`scn-earthquake-01`, 6 Qubits)

Scenario: Metro Sector 7 Earthquake (4 UAVs, 4 rescue targets, 6-qubit QUBO formulation with zero slack qubits via direct pairwise quadratic penalties).
QAOA Configuration: `reps=1`, `shots=512`, `optimizer=COBYLA`, `maxiter=40`, `seed=42`.

| Solver | Feasibility | Targets Covered | Objective Score (Lower is Better) | Execution Time (s) |
|---|---|---:|---:|---:|
| **QAOA (`StatevectorSampler`)** | `FEASIBLE` | 2 | **-0.1581** | 6.257 |
| **Exact Enumeration** | `True` | 2 | **-0.1581** | 0.001543 |
| **Simulated Annealing** | `True` | 2 | **-0.1581** | 0.010783 |
| **Greedy Baseline** | `True` | 2 | -0.1467 | 0.000019 |

### Key Observations
- QAOA matched the exact global optimum (`-0.1581`) and outperformed the Greedy baseline (`-0.1467`).
- On small 6-qubit problem instances, classical exact enumeration and simulated annealing remain orders of magnitude faster than classical statevector simulation of QAOA; no quantum runtime advantage is claimed.

---

## 2. UAV Health Prediction: Classical GRU vs. Hybrid Quantum GRU

Dataset: Deterministic synthetic multivariate telemetry (`180` flight episodes, `540` sequences of shape `(20, 7)`), strictly split by `episode_id` (`375` train / `81` val / `84` test) to eliminate sequence leakage.
Training: `12` epochs, `Adam (lr=3e-3)`, class-weighted `CrossEntropyLoss`, `seed=42`.

| Metric | Classical GRU | Hybrid Quantum GRU (4-Qubit PennyLane VQC) |
|---|---:|---:|
| Trainable Parameters | 4,529 | 4,121 |
| Test Accuracy | 1.0000 | 1.0000 |
| Macro Precision | 1.0000 | 1.0000 |
| Macro Recall | 1.0000 | 1.0000 |
| Macro F1-Score | 1.0000 | 1.0000 |
| Training Time (12 epochs, CPU) | 28.489 s | 13.187 s |
| Inference Latency (per sample) | 0.0769 ms | 0.3532 ms |

### Key Observations
- Both models achieved `1.0000` macro F1 on the synthetic held-out test episodes, demonstrating that the 4-qubit PennyLane `TorchLayer` trains cleanly end-to-end via PyTorch backpropagation.
- Per-sample inference latency is ~4.6x higher on the hybrid quantum model (`0.3532 ms` vs `0.0769 ms`) due to quantum circuit statevector simulation overhead, which remains well within real-time simulation budgets.
