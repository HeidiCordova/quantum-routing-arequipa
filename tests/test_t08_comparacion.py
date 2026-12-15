"""T08: tabla y gráficos de comparación (HU-06).

Cubre CA-06.1 (tabla con todas las columnas) y CA-06.2 (gráficos guardados).
También verifica las funciones auxiliares de compare.py con datos reales.
"""

import matplotlib

matplotlib.use("Agg")  # sin ventana: sirve en la CI

import numpy as np
import pandas as pd
import pytest

from qroute.classical import brute_force, clarke_wright
from qroute.compare import (
    TABLE_COLUMNS,
    all_route_costs,
    circuit_metrics,
    comparison_table,
    count_route_evaluations,
    format_route,
    grover_runs,
    plot_distance_bars,
    plot_grover_histogram,
    success_rate,
)
from qroute.data import load_distance_matrix
from qroute.encoding import index_to_route
from qroute.grover import grover_minimum, grover_search

N_QUBITS = 5
COSTOS_PRUEBA = np.random.default_rng(2026).uniform(5.0, 30.0, size=24).round(2)

RESULTADOS = [
    dict(method="Fuerza bruta", route=(4, 2, 3, 1), cost=10.0, evaluations=24),
    dict(method="Clarke–Wright", route=(1, 3, 2, 4), cost=10.5, evaluations=30),
    dict(method="Grover", route=(4, 2, 3, 1), cost=10.0, evaluations=160, qubits=5, depth=627),
]


# --- CA-06.1: tabla -------------------------------------------------------

def test_tabla_tiene_todas_las_columnas_y_una_fila_por_metodo():  # CA-06.1
    tabla = comparison_table(RESULTADOS)
    assert list(tabla.columns) == TABLE_COLUMNS
    assert len(tabla) == 3
    assert tabla["Método"].tolist() == ["Fuerza bruta", "Clarke–Wright", "Grover"]


def test_error_contra_el_optimo_en_km_y_porcentaje():  # CA-06.1
    tabla = comparison_table(RESULTADOS).set_index("Método")
    assert tabla.loc["Fuerza bruta", "Error vs. óptimo (km)"] == 0
    assert tabla.loc["Clarke–Wright", "Error vs. óptimo (km)"] == pytest.approx(0.5)
    assert tabla.loc["Clarke–Wright", "Error vs. óptimo (%)"] == pytest.approx(5.0)


def test_qubits_y_profundidad_solo_aplican_a_grover():  # CA-06.1
    tabla = comparison_table(RESULTADOS).set_index("Método")
    assert tabla.loc["Grover", "Qubits"] == 5
    assert tabla.loc["Grover", "Profundidad del circuito"] == 627
    assert tabla.loc["Fuerza bruta", "Qubits"] == "—"
    assert tabla.loc["Clarke–Wright", "Profundidad del circuito"] == "—"


def test_la_tabla_rechaza_entradas_incompletas():
    with pytest.raises(ValueError):
        comparison_table([])
    with pytest.raises(ValueError):
        comparison_table([dict(method="X", route=(1,), cost=1.0)])  # falta evaluations


def test_formato_de_ruta_con_y_sin_ids_de_la_tesis():
    assert format_route((4, 2, 3, 1)) == "0-4-2-3-1-0"
    assert format_route((4, 2, 3, 1), labels=[0, 60, 66, 65, 17]) == "0-17-66-65-60-0"


# --- CA-06.2: gráficos ----------------------------------------------------

def test_histograma_se_genera_y_se_guarda(tmp_path):  # CA-06.2
    counts = grover_search([13], N_QUBITS, shots=256, seed=7)
    destino = tmp_path / "histograma.png"
    fig = plot_grover_histogram(counts, N_QUBITS, optimal_index=13, n_valid=24, path=destino)
    assert destino.exists() and destino.stat().st_size > 0
    matplotlib.pyplot.close(fig)


def test_barras_se_generan_y_se_guardan(tmp_path):  # CA-06.2
    destino = tmp_path / "barras.png"
    fig = plot_distance_bars(comparison_table(RESULTADOS), path=destino)
    assert destino.exists() and destino.stat().st_size > 0
    matplotlib.pyplot.close(fig)


# --- Métricas y corridas --------------------------------------------------

def test_metricas_del_circuito_son_positivas():
    metricas = circuit_metrics([13], N_QUBITS)
    assert metricas["depth"] > 0
    assert metricas["cx"] > 0
    assert metricas["iterations"] == 4  # floor(pi/4 * sqrt(32))


def test_cuenta_de_evaluaciones_de_la_fuerza_bruta_es_24():
    dist = load_distance_matrix()
    (_, _, evaluaciones), contadas = count_route_evaluations(brute_force, dist)
    assert evaluaciones == 24
    assert contadas == 24


def test_la_cuenta_restaura_route_cost():
    import qroute.classical as classical

    original = classical.route_cost
    count_route_evaluations(clarke_wright, load_distance_matrix())
    assert classical.route_cost is original


def test_corridas_de_grover_tienen_el_formato_de_t07():
    corridas = grover_runs(COSTOS_PRUEBA, N_QUBITS, seeds=range(3))
    assert list(corridas.columns) == [
        "semilla", "indice", "ruta", "costo", "costo_optimo", "acierto", "llamadas_oraculo",
    ]
    assert len(corridas) == 3
    assert (corridas["llamadas_oraculo"] > 0).all()
    assert 0.0 <= success_rate(corridas) <= 1.0


# --- Integración con los datos reales ------------------------------------

def test_tabla_con_datos_reales_de_la_tesis():  # CA-06.1
    dist = load_distance_matrix()
    costs = all_route_costs(dist)
    assert len(costs) == 24

    ruta_bf, costo_bf, evals_bf = brute_force(dist)
    (ruta_cw, costo_cw), evals_cw = count_route_evaluations(clarke_wright, dist)
    indice, costo_g, llamadas = grover_minimum(costs, N_QUBITS, seed=0)

    tabla = comparison_table([
        dict(method="Fuerza bruta", route=ruta_bf, cost=costo_bf, evaluations=evals_bf),
        dict(method="Clarke–Wright", route=ruta_cw, cost=costo_cw, evaluations=evals_cw),
        dict(method="Grover", route=index_to_route(indice, 4), cost=costo_g,
             evaluations=llamadas, qubits=N_QUBITS, depth=1),
    ])
    assert isinstance(tabla, pd.DataFrame)
    assert (tabla["Error vs. óptimo (km)"] >= -1e-9).all()  # ningún método supera al óptimo exacto
    assert costo_bf == pytest.approx(min(costs))
