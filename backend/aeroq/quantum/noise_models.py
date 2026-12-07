"""Quantum noise models for Qiskit Aer simulation."""

from qiskit_aer.noise import NoiseModel, ReadoutError, depolarizing_error


def build_aer_noise_model(
    single_qubit_error: float = 0.005,
    two_qubit_error: float = 0.02,
    readout_error: float = 0.02,
) -> NoiseModel:
    """Build a realistic NISQ depolarizing + readout noise model for AerSimulator."""
    noise_model = NoiseModel()
    err_1q = depolarizing_error(single_qubit_error, 1)
    err_2q = depolarizing_error(two_qubit_error, 2)
    noise_model.add_all_qubit_quantum_error(err_1q, ["rx", "ry", "rz", "h", "x"])
    noise_model.add_all_qubit_quantum_error(err_2q, ["cx", "cz", "rzz"])

    p0_given_1 = readout_error
    p1_given_0 = readout_error
    ro_err = ReadoutError([[1.0 - p1_given_0, p1_given_0], [p0_given_1, 1.0 - p0_given_1]])
    noise_model.add_all_qubit_readout_error(ro_err)
    return noise_model
