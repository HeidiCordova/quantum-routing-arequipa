"""Gráficos para entender qué simula el caso: rutas, amplificación de Grover y búsqueda del mínimo.

Todo sale del mismo código del paquete (Qiskit + matplotlib); nada está dibujado a mano.
Cubre el apoyo a HU-06/HU-07 (explicar el modelo). Lo usa `notebooks/explicacion_visual.ipynb`.

Orden sugerido para entender el caso:
    1. plot_map / plot_route_gallery   -> qué rutas existen (24 con 4 clientes)
    2. plot_cost_ranking               -> cuánto cuesta cada una
    3. plot_one_iteration              -> qué hace UNA vuelta de Grover (oráculo y difusor)
    4. plot_amplification              -> cómo crece la probabilidad de la ruta marcada
    5. plot_circuit_blocks             -> el circuito cuántico
    6. trace_minimum / plot_trace      -> cómo la búsqueda de mínimo llega al óptimo
"""

from __future__ import annotations

from math import ceil, cos, radians, sqrt
from pathlib import Path

import numpy as np
import pandas as pd

from qroute.data import DATA_DIR
from qroute.encoding import index_to_route
from qroute.grover import (
    build_oracle,
    diffuser,
    grover_circuit,
    max_oracle_calls,
)

C_BEST = "#2e7d32"     # ruta óptima
C_CW = "#ef6c00"       # Clarke–Wright
C_START = "#6a1b9a"    # ruta de arranque de Dürr–Høyer
C_BASE = "#1f77b4"
C_GRAY = "#9e9e9e"


# ---------------------------------------------------------------------------
# Datos geográficos
# ---------------------------------------------------------------------------

def load_coordinates(ids, path: Path | str | None = None) -> np.ndarray:
    """Posiciones (x, y) en km de los nodos `ids`, con el depósito (ids[0]) en el origen.

    Lee lat/lon de `data/raw/clientes.csv` y las pasa a un plano local en km.
    Son posiciones en línea recta: sirven para dibujar, no para medir
    (las distancias del caso son viales, de OSRM).
    """
    path = Path(path) if path else DATA_DIR / "raw" / "clientes.csv"
    table = pd.read_csv(path).set_index("id")
    lat0, lon0 = table.loc[ids[0], ["lat", "lon"]]
    xy = []
    for node in ids:
        lat, lon = table.loc[node, ["lat", "lon"]]
        xy.append(((lon - lon0) * 111.32 * cos(radians(lat0)), (lat - lat0) * 110.57))
    return np.array(xy)


# ---------------------------------------------------------------------------
# 1. Mapa y galería de rutas
# ---------------------------------------------------------------------------

def _draw_route(ax, xy, route, color, lw=1.6, small=False):
    nodes = [0, *route, 0]
    for a, b in zip(nodes, nodes[1:]):
        ax.annotate("", xy=xy[b], xytext=xy[a],
                    arrowprops=dict(arrowstyle="->", color=color, lw=lw, shrinkA=4, shrinkB=4))
    ax.scatter(xy[1:, 0], xy[1:, 1], s=28 if small else 70, color=C_BASE, zorder=3)
    ax.scatter(*xy[0], s=48 if small else 110, marker="s", color="black", zorder=4)


def plot_map(xy, ids, route=None, color=C_BEST, path=None, title="Depósito y clientes (posiciones reales)"):
    """Depósito (cuadrado negro) y clientes; opcionalmente una ruta con flechas numeradas."""
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(6, 6))
    if route is not None:
        _draw_route(ax, xy, route, color)
    else:
        ax.scatter(xy[1:, 0], xy[1:, 1], s=70, color=C_BASE, zorder=3)
        ax.scatter(*xy[0], s=110, marker="s", color="black", zorder=4)
    for i, (x, y) in enumerate(xy):
        label = f"Depósito ({ids[i]})" if i == 0 else f"{i}  (nodo {ids[i]})"
        ax.annotate(label, (x, y), xytext=(7, 7), textcoords="offset points", fontsize=9)
    ax.set_xlabel("Este-oeste (km)")
    ax.set_ylabel("Norte-sur (km)")
    ax.set_title(title)
    ax.set_aspect("equal")
    ax.grid(alpha=0.25)
    fig.tight_layout()
    _save(fig, path)
    return fig


def plot_route_gallery(xy, costs, n_clients, best_index=None, cw_index=None, start_index=None,
                       path=None, ncols=6):
    """Las n! rutas posibles en pequeños mapas, ordenadas de menor a mayor distancia.

    Cada mini-mapa muestra el recorrido con flechas y su distancia en km. El borde
    verde marca el óptimo; el naranja, Clarke–Wright; el morado, la ruta con la
    que arranca la búsqueda (si se indican).
    """
    import matplotlib.pyplot as plt

    order = np.argsort(costs)
    n = len(order)
    nrows = ceil(n / ncols)
    fig, axes = plt.subplots(nrows, ncols, figsize=(2.6 * ncols, 2.7 * nrows))
    for ax in np.atleast_1d(axes).ravel():
        ax.axis("off")
    for rank, idx in enumerate(order):
        ax = np.atleast_1d(axes).ravel()[rank]
        ax.axis("on")
        color = C_BEST if idx == best_index else C_CW if idx == cw_index else C_START if idx == start_index else C_GRAY
        _draw_route(ax, xy, index_to_route(int(idx), n_clients), color=color, lw=1.0, small=True)
        tag = " (óptima)" if idx == best_index else " (C-W)" if idx == cw_index else " (inicio)" if idx == start_index else ""
        ax.set_title(f"#{rank + 1}  índice {idx}  {costs[idx]:.2f} km{tag}", fontsize=8)
        ax.set_xticks([])
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_edgecolor(color)
            spine.set_linewidth(2.2 if color != C_GRAY else 0.6)
    fig.suptitle("Las 24 rutas posibles, de la más corta a la más larga", fontsize=12)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    _save(fig, path)
    return fig


def plot_cost_ranking(costs, n_clients, ids, best_index=None, cw_index=None, start_index=None, path=None):
    """Distancia de cada una de las n! rutas, ordenadas. Es lo que ve el oráculo de Grover."""
    import matplotlib.pyplot as plt

    from qroute.compare import format_route

    order = np.argsort(costs)
    fig, ax = plt.subplots(figsize=(9, 7))
    colors = [C_BEST if i == best_index else C_CW if i == cw_index else C_START if i == start_index else C_BASE
              for i in order]
    ax.barh(range(len(order)), [costs[i] for i in order], color=colors)
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels([f"{i:>2}  {format_route(index_to_route(int(i), n_clients), ids)}" for i in order],
                       fontsize=7, family="monospace")
    ax.invert_yaxis()
    lo, hi = min(costs), max(costs)
    ax.set_xlim(lo * 0.9, hi * 1.02)
    ax.set_xlabel("Distancia total (km) — el eje no parte de cero para ver las diferencias")
    ax.set_title("Costo de cada ruta (índice y recorrido con nodos de la tesis)")
    for pos, i in enumerate(order[:3]):
        ax.text(costs[i], pos, f"  {costs[i]:.4f}", va="center", fontsize=7)
    fig.tight_layout()
    _save(fig, path)
    return fig


# ---------------------------------------------------------------------------
# 2. Qué hace Grover
# ---------------------------------------------------------------------------

def amplitudes_one_iteration(marked_indices, n_qubits: int) -> dict[str, np.ndarray]:
    """Amplitudes (con signo) tras H, tras el oráculo y tras el difusor: una vuelta de Grover."""
    from qiskit import QuantumCircuit
    from qiskit.quantum_info import Statevector

    prep = QuantumCircuit(n_qubits)
    prep.h(range(n_qubits))
    state = Statevector(prep)
    after_h = state.data.real.copy()
    state = state.evolve(build_oracle(marked_indices, n_qubits))
    after_oracle = state.data.real.copy()
    state = state.evolve(diffuser(n_qubits))
    after_diff = state.data.real.copy()
    return {"Inicio: superposición uniforme": after_h,
            "Tras el oráculo (marca con signo −)": after_oracle,
            "Tras el difusor (refleja sobre la media)": after_diff}


def plot_one_iteration(marked_indices, n_qubits: int, n_valid: int, path=None):
    """Tres paneles con las amplitudes de los 2**n estados antes y después de una vuelta de Grover."""
    import matplotlib.pyplot as plt

    steps = amplitudes_one_iteration(marked_indices, n_qubits)
    n_states = 2**n_qubits
    marked = set(marked_indices)
    fig, axes = plt.subplots(len(steps), 1, figsize=(10, 8), sharex=True, sharey=True)
    for ax, (name, amp) in zip(axes, steps.items()):
        colors = [C_BEST if i in marked else (C_GRAY if i >= n_valid else C_BASE) for i in range(n_states)]
        ax.bar(range(n_states), amp, color=colors)
        ax.axhline(amp.mean(), color="black", ls="--", lw=1)
        ax.axhline(0, color="black", lw=0.6)
        ax.set_ylabel("Amplitud")
        ax.set_title(f"{name}   (línea punteada = media de las amplitudes: {amp.mean():.3f})", fontsize=10)
    axes[-1].set_xticks(range(n_states))
    axes[-1].set_xticklabels([format(i, f"0{n_qubits}b") for i in range(n_states)], rotation=90, fontsize=7)
    axes[-1].set_xlabel("Estado (índice de ruta en binario). Verde: ruta marcada · azul: otras rutas · gris: estados sin ruta")
    fig.tight_layout()
    _save(fig, path)
    return fig


def grover_probabilities(marked_indices, n_qubits: int, max_iterations: int) -> np.ndarray:
    """Matriz (max_iterations + 1) x 2**n con la probabilidad exacta de cada estado tras k vueltas."""
    from qiskit.quantum_info import Statevector

    rows = []
    for k in range(max_iterations + 1):
        qc = grover_circuit(marked_indices, n_qubits, k, measure=False)
        rows.append(Statevector(qc).probabilities())
    return np.array(rows)


def plot_amplification(marked_indices, n_qubits: int, n_valid: int, max_iterations: int = 8,
                       show_steps=(0, 1, 2, 3, 4), path=None):
    """Cómo cambia la probabilidad: curva de P(marcado) por iteración y estados en iteraciones elegidas."""
    import matplotlib.pyplot as plt

    from qroute.grover import optimal_iterations

    probs = grover_probabilities(marked_indices, n_qubits, max_iterations)
    marked = sorted(set(marked_indices))
    p_marked = probs[:, marked].sum(axis=1)
    k_opt = optimal_iterations(n_qubits, len(marked))
    n_states = 2**n_qubits

    fig = plt.figure(figsize=(11, 7))
    gs = fig.add_gridspec(2, len(show_steps), height_ratios=[1.1, 1])
    ax = fig.add_subplot(gs[0, :])
    ax.plot(range(max_iterations + 1), p_marked, "o-", color=C_BEST, lw=2)
    ax.axvline(k_opt, color="black", ls="--", lw=1)
    ax.text(k_opt, 0.05, f"  óptimo: {k_opt} iteraciones", fontsize=9)
    for k, p in enumerate(p_marked):
        ax.annotate(f"{p:.0%}", (k, p), xytext=(0, 7), textcoords="offset points", ha="center", fontsize=8)
    ax.set_xlabel("Iteraciones de Grover (oráculo + difusor)")
    ax.set_ylabel("Probabilidad de medir la ruta marcada")
    ax.set_ylim(0, 1.12)
    ax.set_title("Si te pasas de iteraciones, la probabilidad vuelve a bajar")
    for col, k in enumerate(show_steps):
        axk = fig.add_subplot(gs[1, col])
        colors = [C_BEST if i in marked else (C_GRAY if i >= n_valid else C_BASE) for i in range(n_states)]
        axk.bar(range(n_states), probs[k], color=colors, width=1.0)
        axk.set_ylim(0, 1.05)
        axk.set_title(f"k = {k}", fontsize=10)
        axk.set_xticks([])
        if col:
            axk.set_yticks([])
        else:
            axk.set_ylabel("Probabilidad")
    fig.tight_layout()
    _save(fig, path)
    return fig


def plot_circuit_blocks(marked_indices, n_qubits: int, iterations: int = 2, path=None):
    """Circuito de Grover dibujado por bloques: H, (Oráculo + Difusor) × k, medición."""
    from qiskit import QuantumCircuit

    qc = QuantumCircuit(n_qubits, n_qubits)
    qc.h(range(n_qubits))
    qc.barrier()
    oracle = build_oracle(marked_indices, n_qubits).to_gate(label="Oráculo")
    diff = diffuser(n_qubits).to_gate(label="Difusor")
    for _ in range(iterations):
        qc.append(oracle, range(n_qubits))
        qc.append(diff, range(n_qubits))
        qc.barrier()
    qc.measure(range(n_qubits), range(n_qubits))
    fig = qc.draw("mpl", fold=-1)
    _save(fig, path)
    return fig


# ---------------------------------------------------------------------------
# 3. Cómo llega al mínimo (Dürr–Høyer)
# ---------------------------------------------------------------------------

def trace_minimum(costs, n_qubits: int, seed: int | None = 0, max_calls: int | None = None) -> dict:
    """Misma búsqueda que `grover.grover_minimum`, pero registrando cada intento.

    Replica su lógica y su orden de números aleatorios; la prueba T-visual verifica
    que con la misma semilla devuelve el mismo (índice, costo, llamadas).

    Devuelve un dict con: start (índice de arranque), attempts (lista de intentos),
    best, cost, calls, first_best_call (llamadas acumuladas cuando apareció el óptimo final).
    """
    from qiskit import transpile
    from qiskit_aer import AerSimulator

    costs = [float(c) for c in costs]
    n_valid = len(costs)
    if max_calls is None:
        max_calls = max_oracle_calls(n_qubits)
    rng = np.random.default_rng(seed)
    sim = AerSimulator()
    cache: dict = {}

    def measure_once(marked, j):
        key = (tuple(marked), j)
        if key not in cache:
            cache[key] = transpile(grover_circuit(marked, n_qubits, j), sim)
        result = sim.run(cache[key], shots=1, seed_simulator=int(rng.integers(2**31))).result()
        return int(next(iter(result.get_counts())), 2)

    best = int(rng.integers(n_valid))
    start = best
    calls = 0
    m_max = sqrt(2**n_qubits)
    attempts = []
    stage = 0
    while calls < max_calls:
        marked = [i for i in range(n_valid) if costs[i] < costs[best]]
        m = 1.0
        improved = False
        while calls < max_calls:
            j = int(rng.integers(ceil(m)))
            index = measure_once(marked, j)
            calls += j
            better = index < n_valid and costs[index] < costs[best]
            attempts.append(dict(stage=stage, threshold_index=best, threshold_cost=costs[best],
                                 n_marked=len(marked), iterations=j, measured_index=index,
                                 measured_cost=costs[index] if index < n_valid else None,
                                 improved=better, calls=calls))
            if better:
                best = index
                improved = True
                break
            m = min(m * 6 / 5, m_max)
        stage += 1
        if not improved:
            break
    first = next((a["calls"] for a in attempts if a["improved"] and a["measured_index"] == best), calls)
    return dict(start=start, attempts=attempts, best=best, cost=costs[best], calls=calls,
                first_best_call=first, budget=max_calls)


def plot_trace(trace: dict, costs, path=None):
    """Mejor costo encontrado vs. llamadas acumuladas al oráculo, e intentos individuales."""
    import matplotlib.pyplot as plt

    costs = [float(c) for c in costs]
    att = trace["attempts"]
    xs = [0] + [a["calls"] for a in att if a["improved"]]
    ys = [costs[trace["start"]]] + [a["measured_cost"] for a in att if a["improved"]]
    xs.append(trace["calls"])
    ys.append(ys[-1])

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 7), sharex=True,
                                   gridspec_kw={"height_ratios": [1, 1.1]})
    ax1.step(xs, ys, where="post", color=C_BEST, lw=2)
    ax1.scatter(xs[:-1], ys[:-1], color=C_BEST, zorder=3)
    ax1.axvline(trace["first_best_call"], color="black", ls="--", lw=1)
    ax1.text(trace["first_best_call"], max(ys), "  aparece el óptimo", fontsize=9, va="top")
    ax1.axvline(trace["budget"], color=C_GRAY, ls=":", lw=1.5)
    ax1.text(trace["budget"], max(ys), "presupuesto  ", fontsize=9, va="top", ha="right", color="black")
    ax1.set_ylabel("Mejor costo hallado (km)")
    ax1.set_title("La búsqueda baja el umbral cada vez que mide una ruta más barata")

    for a in att:
        if a["measured_cost"] is None:
            continue
        ax2.scatter(a["calls"], a["measured_cost"], s=26, color=C_BEST if a["improved"] else C_GRAY, zorder=3)
    ax2.axhline(min(costs), color=C_BEST, ls="--", lw=1)
    ax2.axvline(trace["first_best_call"], color="black", ls="--", lw=1)
    ax2.set_xlabel("Llamadas acumuladas al oráculo")
    ax2.set_ylabel("Costo de la ruta medida (km)")
    ax2.set_title("Cada punto es una medición. Verde: mejoró el umbral · gris: no mejoró")
    fig.tight_layout()
    _save(fig, path)
    return fig


def _save(fig, path) -> None:
    if path is not None:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(path, dpi=150, bbox_inches="tight")
