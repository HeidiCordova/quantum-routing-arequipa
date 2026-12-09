"""Oráculo, difusor y búsqueda del mínimo con Grover (Qiskit + Aer).

Responsable: Heidi. Cubre HU-04 y HU-05.
"""


def build_oracle(marked_indices, n_qubits: int):
    """Oráculo de fase que invierte el signo de los estados marcados."""
    raise NotImplementedError("HU-04: pendiente")


def grover_search(marked_indices, n_qubits: int, iterations: int | None = None, shots: int = 1024):
    """Ejecuta Grover en AerSimulator y devuelve los conteos."""
    raise NotImplementedError("HU-04: pendiente")


def grover_minimum(costs, n_qubits: int, seed: int | None = None):
    """Búsqueda del mínimo con umbral iterativo (Dürr–Høyer). Devuelve (índice, costo, llamadas_al_oráculo)."""
    raise NotImplementedError("HU-05: pendiente")
