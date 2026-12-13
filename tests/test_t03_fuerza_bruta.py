"""T03: fuerza bruta evalúa las 24 rutas y devuelve el óptimo exacto."""

from itertools import permutations
from pathlib import Path

import pytest

from qroute.classical import brute_force, route_cost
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
def test_fuerza_bruta_evalua_todas_las_rutas_y_devuelve_el_optimo(dist):
    route, cost, evaluations = brute_force(dist)
    expected_cost = min(
        route_cost(candidate, dist)
        for candidate in permutations(range(1, len(dist)))
    )

    assert evaluations == 24
    assert sorted(route) == list(range(1, len(dist)))
    assert cost == pytest.approx(expected_cost)
    assert cost == pytest.approx(route_cost(route, dist))