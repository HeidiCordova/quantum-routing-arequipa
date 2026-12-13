"""Carga de datos de la tesis UCSM 2026.

Responsable: Integrante 2 (datos). Cubre HU-01.
"""

from pathlib import Path

import numpy as np

DATA_DIR = Path(__file__).resolve().parents[2] / "data"


def load_distance_matrix(path: Path | str | None = None) -> np.ndarray:
    """Devuelve la matriz de distancias (km) depósito + clientes como numpy.ndarray.

    Por defecto carga la submatriz de 5 nodos usada por el caso. El índice 0
    corresponde al depósito de Yanahuara.

    Raises:
        ValueError: si el archivo no contiene una matriz cuadrada válida.
    """
    matrix_path = (
        DATA_DIR / "processed" / "distancias_4c.csv"
        if path is None
        else Path(path)
    )
    raw_matrix = np.loadtxt(matrix_path, delimiter=",", skiprows=1)
    raw_matrix = np.atleast_2d(raw_matrix)
    if raw_matrix.shape[1] < 2:
        raise ValueError("La matriz de distancias debe incluir IDs de fila")
    matrix = raw_matrix[:, 1:]

    if matrix.ndim != 2 or matrix.shape[0] != matrix.shape[1]:
        raise ValueError("La matriz de distancias debe ser cuadrada")
    if not np.all(np.isfinite(matrix)):
        raise ValueError("La matriz de distancias debe contener solo valores finitos")
    if not np.all(np.diag(matrix) == 0):
        raise ValueError("La diagonal de la matriz de distancias debe ser cero")
    if np.any(matrix < 0):
        raise ValueError("La matriz de distancias no puede contener valores negativos")

    return matrix
