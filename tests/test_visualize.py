"""Pruebas de visualize.py: los gráficos explicativos usan los mismos cálculos que el paquete."""

import matplotlib

matplotlib.use("Agg")

import numpy as np
import pytest

from qroute.compare import all_route_costs
from qroute.data import load_distance_matrix
from qroute.grover import grover_minimum
from qroute.visualize import (
    amplitudes_one_iteration,
    grover_probabilities,
    load_coordinates,
    plot_amplification,
    plot_cost_ranking,
    plot_one_iteration,
    plot_route_gallery,
    plot_trace,
    trace_minimum,
)

N_QUBITS = 5
COSTOS = np.random.default_rng(2026).uniform(5.0, 30.0, size=24).round(2)


def test_la_traza_coincide_con_grover_minimum():
    """Si cambia grover_minimum, esta prueba avisa que la traza dejó de reflejarlo."""
    for seed in (0, 1, 2):
        traza = trace_minimum(COSTOS, N_QUBITS, seed=seed)
        indice, costo, llamadas = grover_minimum(COSTOS, N_QUBITS, seed=seed)
        assert (traza["best"], traza["cost"], traza["calls"]) == (indice, costo, llamadas)


def test_una_vuelta_el_oraculo_solo_cambia_el_signo_del_marcado():
    pasos = amplitudes_one_iteration([13], N_QUBITS)
    inicio, oraculo, difusor = pasos.values()
    assert np.allclose(inicio, 1 / np.sqrt(32))
    esperado = inicio.copy()
    esperado[13] *= -1
    assert np.allclose(oraculo, esperado)
    assert abs(difusor[13]) > abs(inicio[13]) * 2  # la marcada crece tras el difusor


def test_la_probabilidad_del_marcado_crece_hasta_el_optimo_y_baja():
    p = grover_probabilities([13], N_QUBITS, 8)[:, 13]
    assert p[0] == pytest.approx(1 / 32)
    assert int(np.argmax(p)) == 4
    assert p[4] > 0.99
    assert p[8] < p[4]


def test_las_coordenadas_tienen_el_deposito_en_el_origen():
    xy = load_coordinates([0, 60, 66, 65, 17])
    assert xy.shape == (5, 2)
    assert np.allclose(xy[0], 0)


def test_los_graficos_se_generan_y_se_guardan(tmp_path):
    dist = load_distance_matrix()
    costs = all_route_costs(dist)
    xy = load_coordinates([0, 60, 66, 65, 17])
    traza = trace_minimum(costs, N_QUBITS, seed=0)
    figuras = {
        "galeria": plot_route_gallery(xy, costs, 4, best_index=int(np.argmin(costs)), path=tmp_path / "g.png"),
        "ranking": plot_cost_ranking(costs, 4, [0, 60, 66, 65, 17], path=tmp_path / "r.png"),
        "vuelta": plot_one_iteration([int(np.argmin(costs))], N_QUBITS, 24, path=tmp_path / "v.png"),
        "amplificacion": plot_amplification([int(np.argmin(costs))], N_QUBITS, 24, path=tmp_path / "a.png"),
        "traza": plot_trace(traza, costs, path=tmp_path / "t.png"),
    }
    for nombre in ("g", "r", "v", "a", "t"):
        assert (tmp_path / f"{nombre}.png").stat().st_size > 0
    for fig in figuras.values():
        matplotlib.pyplot.close(fig)
