"""QAOA quantum circuit construction and inspection helpers."""

from typing import Any
from qiskit.circuit.library import QAOAAnsatz


def inspect_qaoa_circuit(cost_operator: Any, reps: int = 1) -> dict[str, Any]:
    """Construct QAOA ansatz circuit and return structural metrics & ASCII diagram."""
    ansatz = QAOAAnsatz(cost_operator=cost_operator, reps=reps)
    decomposed = ansatz.decompose()
    ops = {str(k): int(v) for k, v in decomposed.count_ops().items()}
    try:
        diagram = str(ansatz.draw(output="text", fold=100))
    except Exception:
        diagram = "QAOAAnsatz"

    return {
        "num_qubits": ansatz.num_qubits,
        "num_parameters": ansatz.num_parameters,
        "depth": decomposed.depth(),
        "gate_counts": ops,
        "diagram": diagram,
    }
