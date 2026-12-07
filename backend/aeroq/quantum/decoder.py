"""Bitstring decoding for QAOA and classical QUBO solutions."""

from aeroq.quantum.qubo_builder import CandidatePair, MissionQuboProblem


def decode_decision_bitstring(
    bitstring: str,
    problem: MissionQuboProblem,
) -> list[CandidatePair]:
    """Decode a bitstring (decision vars first) into selected CandidatePair objects."""
    n_dec = len(problem.pairs)
    selected: list[CandidatePair] = []
    for i in range(min(n_dec, len(bitstring))):
        if bitstring[i] == "1":
            selected.append(problem.pairs[i])
    return selected
