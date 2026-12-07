"""Pytest configuration: initialize Qiskit Aer before PyTorch on Windows to avoid OpenMP DLL contention."""

import os

os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")

try:
    import qiskit_aer  # noqa: F401
except Exception:
    pass
