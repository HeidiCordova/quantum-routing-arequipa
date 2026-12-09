"""Soluciones clásicas: Clarke–Wright (línea base de la tesis) y fuerza bruta (óptimo exacto).

Responsable: Integrante 2. Cubre HU-02.
"""


def route_cost(route, dist) -> float:
    """Costo de depósito -> route[0] -> ... -> route[-1] -> depósito."""
    nodes = [0, *route, 0]
    return float(sum(dist[a][b] for a, b in zip(nodes, nodes[1:])))


def brute_force(dist):
    """Evalúa todas las permutaciones y devuelve (mejor_ruta, costo, n_evaluaciones)."""
    raise NotImplementedError("HU-02: pendiente")


def clarke_wright(dist):
    """Heurística de ahorros de Clarke–Wright para un vehículo. Devuelve (ruta, costo)."""
    raise NotImplementedError("HU-02: pendiente")
