"""Carga de datos de la tesis UCSM 2026 (Anexo 2: coordenadas, Anexo 4: distancias).

Responsable: Integrante 2 (datos). Cubre HU-01.
"""

from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[2] / "data"


def load_distance_matrix(path: Path | None = None):
    """Devuelve la matriz de distancias (km) depósito + clientes como numpy.ndarray.

    El índice 0 es siempre el depósito de Yanahuara.
    """
    raise NotImplementedError("HU-01: pendiente")
