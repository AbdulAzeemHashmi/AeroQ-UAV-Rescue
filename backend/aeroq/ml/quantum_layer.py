"""PennyLane Variational Quantum Circuit (VQC) integrated with PyTorch."""

import pennylane as qml
import torch.nn as nn


def create_quantum_layer(n_qubits: int = 4, n_layers: int = 2) -> nn.Module:
    """Create a trainable PennyLane TorchLayer with AngleEmbedding and StronglyEntanglingLayers."""
    dev = qml.device("default.qubit", wires=n_qubits)

    @qml.qnode(dev, interface="torch", diff_method="backprop")
    def vqc(inputs, weights):
        qml.AngleEmbedding(inputs, wires=range(n_qubits), rotation="Y")
        qml.StronglyEntanglingLayers(weights, wires=range(n_qubits))
        return [qml.expval(qml.PauliZ(i)) for i in range(n_qubits)]

    weight_shapes = {"weights": (n_layers, n_qubits, 3)}
    return qml.qnn.TorchLayer(vqc, weight_shapes)
