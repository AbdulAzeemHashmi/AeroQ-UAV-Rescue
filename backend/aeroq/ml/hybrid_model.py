"""Hybrid Quantum-Classical GRU model using PennyLane TorchLayer."""

import math
import torch
import torch.nn as nn

from aeroq.ml.quantum_layer import create_quantum_layer


class HybridQuantumGRUClassifier(nn.Module):
    """GRU encoder -> dimension reduction -> 4-qubit PennyLane VQC -> classical head."""

    def __init__(
        self,
        input_size: int = 7,
        hidden_size: int = 32,
        n_qubits: int = 4,
        n_qlayers: int = 2,
        num_classes: int = 3,
    ) -> None:
        super().__init__()
        self.norm = nn.LayerNorm(input_size)
        self.gru = nn.GRU(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=1,
            batch_first=True,
        )
        self.to_quantum = nn.Linear(hidden_size, n_qubits)
        self.quantum_layer = create_quantum_layer(n_qubits=n_qubits, n_layers=n_qlayers)
        self.classifier = nn.Linear(n_qubits, num_classes)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = self.norm(x)
        _, h_n = self.gru(x)
        angles = math.pi * torch.tanh(self.to_quantum(h_n[-1]))
        q_out = self.quantum_layer(angles)
        return self.classifier(q_out)
