"""Pytest configuration for headless matplotlib and OpenMP compatibility on Windows."""

import os

os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
os.environ.setdefault("MPLBACKEND", "Agg")
