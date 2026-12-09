"""Oráculo, difusor y búsqueda con Grover (Qiskit + Aer).

Responsable: Heidi. Cubre HU-04 (CA-04.1, CA-04.2, CA-04.3) y, en el siguiente
paso, HU-05 (grover_minimum).

Convención de Qiskit: el qubit 0 es el bit menos significativo, así que el
índice k se mide como la cadena format(k, "0nb").
"""

from math import floor, pi, sqrt

from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator


def _mcz(qc: QuantumCircuit, qubits) -> None:
    """Z multicontrolada: invierte la fase de |11...1>."""
    *controls, target = qubits
    if not controls:
        qc.z(target)
        return
    qc.h(target)
    qc.mcx(controls, target)
    qc.h(target)


def build_oracle(marked_indices, n_qubits: int) -> QuantumCircuit:
    """Oráculo de fase: |x> -> -|x> si x está marcado, |x> si no (CA-04.1).

    Para cada índice marcado se llevan sus bits en 0 a 1 con X, se aplica una
    Z multicontrolada y se deshacen las X.
    """
    qc = QuantumCircuit(n_qubits, name="Oráculo")
    qubits = list(range(n_qubits))
    for index in sorted(set(marked_indices)):
        if not 0 <= index < 2**n_qubits:
            raise ValueError(f"Índice {index} fuera de rango para {n_qubits} qubits")
        zeros = [q for q in qubits if not (index >> q) & 1]
        if zeros:
            qc.x(zeros)
        _mcz(qc, qubits)
        if zeros:
            qc.x(zeros)
    return qc


def diffuser(n_qubits: int) -> QuantumCircuit:
    """Difusor de Grover: inversión respecto a la media (2|s><s| - I)."""
    qc = QuantumCircuit(n_qubits, name="Difusor")
    qubits = list(range(n_qubits))
    qc.h(qubits)
    qc.x(qubits)
    _mcz(qc, qubits)
    qc.x(qubits)
    qc.h(qubits)
    return qc


def optimal_iterations(n_qubits: int, n_marked: int) -> int:
    """Iteraciones óptimas floor(pi/4 * sqrt(N/M)), con N = 2**n_qubits."""
    if n_marked <= 0:
        return 0
    return max(1, floor(pi / 4 * sqrt(2**n_qubits / n_marked)))


def grover_circuit(marked_indices, n_qubits: int, iterations: int | None = None,
                   measure: bool = True) -> QuantumCircuit:
    """Circuito completo: superposición uniforme + k iteraciones de oráculo y difusor."""
    marked = sorted(set(marked_indices))
    if iterations is None:
        iterations = optimal_iterations(n_qubits, len(marked))
    oracle = build_oracle(marked, n_qubits)
    diff = diffuser(n_qubits)
    qc = QuantumCircuit(n_qubits)
    qc.h(range(n_qubits))
    for _ in range(iterations):
        qc.compose(oracle, inplace=True)
        qc.compose(diff, inplace=True)
    if measure:
        qc.measure_all()
    return qc


def grover_search(marked_indices, n_qubits: int, iterations: int | None = None,
                  shots: int = 1024, seed: int | None = 42) -> dict[str, int]:
    """Ejecuta Grover en AerSimulator y devuelve los conteos {bits: veces} (CA-04.2, CA-04.3)."""
    sim = AerSimulator(seed_simulator=seed)
    qc = transpile(grover_circuit(marked_indices, n_qubits, iterations), sim)
    return sim.run(qc, shots=shots).result().get_counts()


def grover_minimum(costs, n_qubits: int, seed: int | None = None):
    """Búsqueda del mínimo con umbral iterativo (Dürr–Høyer). Devuelve (índice, costo, llamadas_al_oráculo)."""
    raise NotImplementedError("HU-05: pendiente")
