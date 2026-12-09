"""T05: la codificación de rutas es biyectiva y los estados sobrantes son inválidos.

Cubre CA-03.1 y CA-03.2.
"""

from itertools import permutations

import pytest

from qroute.encoding import (
    index_to_bitstring,
    index_to_route,
    is_valid_index,
    n_qubits,
    n_routes,
    route_to_index,
)

N = 4


def test_tamanos_para_4_clientes():
    assert n_routes(N) == 24
    assert n_qubits(N) == 5


def test_biyeccion_indice_ruta():  # CA-03.1
    rutas = [index_to_route(i, N) for i in range(24)]
    assert len(set(rutas)) == 24
    assert set(rutas) == set(permutations(range(1, N + 1)))
    for i, ruta in enumerate(rutas):
        assert route_to_index(ruta) == i


def test_ejemplos_conocidos():
    assert index_to_route(0, N) == (1, 2, 3, 4)
    assert index_to_route(23, N) == (4, 3, 2, 1)


@pytest.mark.parametrize("i", range(24, 32))
def test_estados_sobrantes_invalidos(i):  # CA-03.2
    assert not is_valid_index(i, N)
    with pytest.raises(ValueError):
        index_to_route(i, N)


def test_ruta_invalida_rechazada():
    with pytest.raises(ValueError):
        route_to_index((1, 1, 2, 3))


def test_bitstring_5_qubits():
    assert index_to_bitstring(5, N) == "00101"
    assert index_to_bitstring(23, N) == "10111"
