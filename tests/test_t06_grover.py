"""T06: el oráculo invierte la fase solo de los marcados y Grover amplifica.

Cubre CA-04.1, CA-04.2 y CA-04.3.
"""

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator, Statevector

from qroute.grover import build_oracle, grover_search, optimal_iterations

N_QUBITS = 5


def test_oraculo_es_diagonal_con_signo_en_marcados():  # CA-04.1
    marcados = {3, 17, 22}
    op = Operator(build_oracle(marcados, N_QUBITS)).data
    esperado = np.diag([-1 if i in marcados else 1 for i in range(2**N_QUBITS)])
    assert np.allclose(op, esperado)


def test_oraculo_sobre_superposicion():  # CA-04.1
    qc = QuantumCircuit(N_QUBITS)
    qc.h(range(N_QUBITS))
    qc.compose(build_oracle([7], N_QUBITS), inplace=True)
    amps = Statevector(qc).data
    signos = np.sign(amps.real)
    assert signos[7] == -1
    assert all(signos[i] == 1 for i in range(2**N_QUBITS) if i != 7)


def test_iteraciones_optimas():
    assert optimal_iterations(N_QUBITS, 1) == 4


def test_amplificacion_un_marcado():  # CA-04.2
    objetivo = 13
    counts = grover_search([objetivo], N_QUBITS, shots=2048, seed=7)
    prob = counts.get(format(objetivo, f"0{N_QUBITS}b"), 0) / 2048
    assert prob >= 0.90


def test_reproducible_con_semilla():  # CA-04.3
    a = grover_search([5], N_QUBITS, shots=512, seed=123)
    b = grover_search([5], N_QUBITS, shots=512, seed=123)
    assert a == b
