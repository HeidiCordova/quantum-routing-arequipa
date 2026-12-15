"""Métricas y gráficos de la comparación cuántico vs. clásico.

Responsable: Integrante 3. Cubre HU-06 (CA-06.1 y CA-06.2).

Aquí vive la lógica de la comparación; el notebook solo la orquesta (AD-08).

Formato de un resultado (un dict por método) que recibe `comparison_table`:

    {
        "method": "Fuerza bruta",        # nombre que aparece en la tabla
        "route": (4, 2, 3, 1),           # clientes en orden de visita (sin el depósito)
        "cost": 12.3355,                 # distancia total en km
        "evaluations": 24,               # rutas evaluadas o llamadas al oráculo
        "qubits": None,                  # solo Grover
        "depth": None,                   # solo Grover (profundidad compilada)
        "route_text": None,              # opcional: ruta ya formateada (p. ej. con IDs de la tesis)
    }
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from qroute.classical import route_cost
from qroute.encoding import index_to_route, n_routes
from qroute.grover import grover_circuit, grover_minimum, optimal_iterations

# Columnas de la tabla de comparación (CA-06.1)
COL_METHOD = "Método"
COL_ROUTE = "Ruta"
COL_KM = "Distancia (km)"
COL_ERR_KM = "Error vs. óptimo (km)"
COL_ERR_PCT = "Error vs. óptimo (%)"
COL_EVALS = "Evaluaciones / llamadas al oráculo"
COL_QUBITS = "Qubits"
COL_DEPTH = "Profundidad del circuito"

TABLE_COLUMNS = [
    COL_METHOD, COL_ROUTE, COL_KM, COL_ERR_KM, COL_ERR_PCT,
    COL_EVALS, COL_QUBITS, COL_DEPTH,
]

RUN_COLUMNS = [
    "semilla", "indice", "ruta", "costo", "costo_optimo", "acierto", "llamadas_oraculo",
]

_REQUIRED_KEYS = ("method", "route", "cost", "evaluations")
_NO_APLICA = "—"

# Compuertas base para medir la profundidad (mismo criterio que usa el equipo)
BASIS_GATES = ["cx", "rz", "sx", "x"]


# ---------------------------------------------------------------------------
# Costos y formato de rutas
# ---------------------------------------------------------------------------

def all_route_costs(dist) -> list[float]:
    """Costo de las n! rutas: costs[i] = route_cost(index_to_route(i, n), dist).

    n es el número de clientes (len(dist) - 1). Con 4 clientes devuelve 24 costos.
    """
    n_clients = len(dist) - 1
    return [
        route_cost(index_to_route(i, n_clients), dist)
        for i in range(n_routes(n_clients))
    ]


def format_route(route, labels=None) -> str:
    """Ruta como texto 'depósito-...-depósito'.

    Con `labels` (lista o dict índice -> ID) se muestran los IDs de la tesis en
    lugar de los índices de la submatriz. Ejemplo: (4, 2, 3, 1) con
    labels=[0, 60, 66, 65, 17] -> '0-17-66-65-60-0'.
    """
    nodes = [0, *route, 0]
    if labels is not None:
        nodes = [labels[n] for n in nodes]
    return "-".join(str(n) for n in nodes)


def count_route_evaluations(func, *args, **kwargs):
    """Ejecuta `func(*args, **kwargs)` y cuenta cuántas veces se evaluó el costo de una ruta.

    Sirve para la columna de evaluaciones de los métodos clásicos sin tocar
    `classical.py`: cuenta las llamadas a `route_cost` mientras corre `func`.
    Devuelve (resultado_de_func, n_evaluaciones).

    Con fuerza bruta y 4 clientes da 24 (rutas completas). Con Clarke–Wright
    cuenta también rutas parciales, así que no es directamente comparable con
    las 24 rutas completas; el informe debe aclararlo.
    """
    import qroute.classical as classical

    original = classical.route_cost
    counter = {"n": 0}

    def counting(route, dist):
        counter["n"] += 1
        return original(route, dist)

    classical.route_cost = counting
    try:
        result = func(*args, **kwargs)
    finally:
        classical.route_cost = original
    return result, counter["n"]


# ---------------------------------------------------------------------------
# Métricas del circuito de Grover
# ---------------------------------------------------------------------------

def circuit_metrics(marked_indices, n_qubits: int, iterations: int | None = None) -> dict:
    """Profundidad y número de CX del circuito de Grover compilado a {cx, rz, sx, x}.

    Si `iterations` es None se usan las óptimas para los índices marcados.
    El resultado depende de cuántos estados se marquen y de cuántas iteraciones
    se hagan, así que debe interpretarse como un circuito representativo, no
    como el de una corrida concreta de `grover_minimum`.
    """
    from qiskit import transpile  # import local: solo se necesita aquí

    marked = sorted(set(marked_indices))
    if iterations is None:
        iterations = optimal_iterations(n_qubits, len(marked))
    circuit = grover_circuit(marked, n_qubits, iterations, measure=False)
    compiled = transpile(circuit, basis_gates=BASIS_GATES, optimization_level=1)
    return {
        "depth": int(compiled.depth()),
        "cx": int(compiled.count_ops().get("cx", 0)),
        "iterations": int(iterations),
        "n_marked": len(marked),
    }


# ---------------------------------------------------------------------------
# Corridas repetidas de Grover (T07)
# ---------------------------------------------------------------------------

def grover_runs(costs, n_qubits: int, seeds=range(20), labels=None) -> pd.DataFrame:
    """Corre `grover_minimum` una vez por semilla y resume cada corrida (CA-05.1).

    Devuelve un DataFrame con: semilla, indice, ruta, costo, costo_optimo,
    acierto (True si el costo coincide con el óptimo) y llamadas_oraculo.
    """
    n_clients = _n_clients_from_costs(costs)
    optimal = float(min(costs))
    rows = []
    for seed in seeds:
        index, cost, calls = grover_minimum(costs, n_qubits, seed=seed)
        rows.append({
            "semilla": seed,
            "indice": index,
            "ruta": format_route(index_to_route(index, n_clients), labels),
            "costo": round(float(cost), 5),
            "costo_optimo": round(optimal, 5),
            "acierto": bool(np.isclose(cost, optimal)),
            "llamadas_oraculo": int(calls),
        })
    return pd.DataFrame(rows, columns=RUN_COLUMNS)


def success_rate(runs: pd.DataFrame) -> float:
    """Fracción de corridas que encontraron el óptimo (entre 0 y 1)."""
    if runs.empty:
        raise ValueError("No hay corridas para calcular la tasa de éxito")
    return float(runs["acierto"].mean())


def _n_clients_from_costs(costs) -> int:
    """Inverso de n!: número de clientes a partir de la cantidad de costos."""
    n_costs = len(costs)
    n = 1
    while n_routes(n) < n_costs:
        n += 1
    if n_routes(n) != n_costs:
        raise ValueError(f"{n_costs} costos no corresponden a n! rutas")
    return n


# ---------------------------------------------------------------------------
# Tabla de comparación (CA-06.1)
# ---------------------------------------------------------------------------

def comparison_table(results, optimal_cost: float | None = None) -> pd.DataFrame:
    """Tabla con una fila por método (CA-06.1).

    Columnas: método, ruta, distancia (km), error vs. óptimo (km y %),
    evaluaciones o llamadas al oráculo, qubits y profundidad del circuito.

    Args:
        results: lista de dicts con las claves method, route, cost y evaluations
            (y opcionalmente qubits y depth, que solo aplican a Grover).
        optimal_cost: costo óptimo de referencia. Si es None se toma el menor
            costo de los resultados, que es el de la fuerza bruta (exacta).

    Raises:
        ValueError: si no hay resultados o a algún dict le falta una clave.
    """
    results = list(results)
    if not results:
        raise ValueError("Se necesita al menos un resultado para armar la tabla")
    for result in results:
        missing = [k for k in _REQUIRED_KEYS if k not in result]
        if missing:
            raise ValueError(
                f"Al resultado {result.get('method', '?')!r} le faltan las claves {missing}"
            )

    optimum = float(min(r["cost"] for r in results)) if optimal_cost is None else float(optimal_cost)
    if optimum <= 0:
        raise ValueError("El costo óptimo debe ser positivo")

    rows = []
    for result in results:
        cost = float(result["cost"])
        err_km = cost - optimum
        rows.append({
            COL_METHOD: result["method"],
            COL_ROUTE: result.get("route_text") or format_route(result["route"]),
            COL_KM: round(cost, 5),
            COL_ERR_KM: round(err_km, 5),
            COL_ERR_PCT: round(100.0 * err_km / optimum, 3),
            COL_EVALS: int(result["evaluations"]),
            COL_QUBITS: result.get("qubits") if result.get("qubits") is not None else _NO_APLICA,
            COL_DEPTH: result.get("depth") if result.get("depth") is not None else _NO_APLICA,
        })
    return pd.DataFrame(rows, columns=TABLE_COLUMNS)


# ---------------------------------------------------------------------------
# Gráficos (CA-06.2)
# ---------------------------------------------------------------------------

def plot_grover_histogram(counts, n_qubits: int, optimal_index: int | None = None,
                          n_valid: int | None = None, path: Path | str | None = None,
                          title: str = "Mediciones de Grover (ronda final)"):
    """Histograma de conteos de Grover sobre los 2**n_qubits estados.

    Resalta en verde la ruta óptima (`optimal_index`) y en gris los estados
    inválidos (índices >= n_valid, que no corresponden a ninguna ruta).
    Guarda la figura en `path` si se indica y la devuelve.
    """
    import matplotlib.pyplot as plt

    n_states = 2**n_qubits
    values = np.zeros(n_states, dtype=int)
    for bits, times in counts.items():
        values[int(bits.replace(" ", ""), 2)] += times
    colors = []
    for i in range(n_states):
        if optimal_index is not None and i == optimal_index:
            colors.append("#2e7d32")
        elif n_valid is not None and i >= n_valid:
            colors.append("#9e9e9e")
        else:
            colors.append("#1f77b4")

    fig, ax = plt.subplots(figsize=(10, 4))
    ax.bar(range(n_states), values, color=colors)
    ax.set_xticks(range(n_states))
    ax.set_xticklabels([format(i, f"0{n_qubits}b") for i in range(n_states)],
                       rotation=90, fontsize=7)
    ax.set_xlabel("Estado medido (índice de ruta en binario)")
    ax.set_ylabel("Conteos")
    ax.set_title(title)
    ax.set_ylim(0, max(values.max(), 1) * 1.15)  # espacio para la anotación
    if optimal_index is not None:
        share = values[optimal_index] / max(values.sum(), 1)
        ax.annotate(f"ruta óptima: {share:.1%}",
                    xy=(optimal_index, values[optimal_index]),
                    xytext=(0, 6), textcoords="offset points", ha="center",
                    fontsize=9, color="#2e7d32")
    fig.tight_layout()
    _save(fig, path)
    return fig


def plot_distance_bars(table: pd.DataFrame, path: Path | str | None = None,
                       title: str = "Distancia total por método"):
    """Barras de distancia (km) por método, con el error vs. óptimo sobre cada barra.

    Las barras parten de cero, así que si los métodos difieren muy poco se
    verán casi iguales; por eso cada barra muestra su valor y su error en %.
    """
    import matplotlib.pyplot as plt

    methods = table[COL_METHOD].tolist()
    km = table[COL_KM].astype(float).tolist()
    err = table[COL_ERR_PCT].astype(float).tolist()

    fig, ax = plt.subplots(figsize=(7, 4.5))
    bars = ax.bar(methods, km, color=["#2e7d32", "#ef6c00", "#1f77b4"][: len(methods)]
                  + ["#6a1b9a"] * max(0, len(methods) - 3))
    for bar, value, pct in zip(bars, km, err):
        ax.annotate(f"{value:.4f} km\n(+{pct:.3f} %)" if pct > 0 else f"{value:.4f} km\n(óptimo)",
                    xy=(bar.get_x() + bar.get_width() / 2, value),
                    xytext=(0, 4), textcoords="offset points", ha="center", fontsize=9)
    ax.set_ylabel("Distancia total (km)")
    ax.set_title(title)
    ax.set_ylim(0, max(km) * 1.18)
    fig.tight_layout()
    _save(fig, path)
    return fig


def _save(fig, path) -> None:
    if path is not None:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(path, dpi=150)
