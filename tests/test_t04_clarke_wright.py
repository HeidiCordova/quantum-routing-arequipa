"""T04: Clarke–Wright devuelve una ruta válida y permite medir su brecha."""

from pathlib import Path

import pytest

from qroute.classical import brute_force, clarke_wright, route_cost
from qroute.data import load_distance_matrix

DATA_DIR = Path(__file__).resolve().parents[1] / "data" / "processed"
DIST = [
    [0, 2, 9, 10, 7],
    [3, 0, 6, 4, 3],
    [4, 7, 0, 8, 5],
    [6, 3, 9, 0, 4],
    [8, 5, 2, 6, 0],
]


@pytest.mark.parametrize(
    "dist",
    [
        DIST,
        load_distance_matrix(DATA_DIR / "distancias_4c.csv"),
        load_distance_matrix(DATA_DIR / "distancias_4c_b.csv"),
    ],
    ids=["inventada", "tesis-ruta-1", "tesis-ruta-2"],
)
def test_clarke_wright_visita_clientes_una_vez_y_reporta_brecha(dist):
    route, cost = clarke_wright(dist)
    optimal_route, optimal_cost, _ = brute_force(dist)

    assert sorted(route) == list(range(1, len(dist)))
    assert cost == pytest.approx(route_cost(route, dist))
    assert cost >= optimal_cost
    assert route_cost(optimal_route, dist) == pytest.approx(optimal_cost)