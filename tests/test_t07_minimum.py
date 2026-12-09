"""T07: grover_minimum encuentra la ruta de costo mínimo.

Cubre CA-05.1 y CA-05.2. Usa 24 costos de prueba; cuando estén los datos de la
tesis se agrega el caso real.
"""

import numpy as np

from qroute.grover import grover_minimum, max_oracle_calls

N_QUBITS = 5
COSTOS = np.random.default_rng(2026).uniform(5.0, 30.0, size=24).round(2)
OPTIMO = int(np.argmin(COSTOS))


def test_acierta_en_al_menos_18_de_20_corridas():  # CA-05.1
    aciertos = sum(grover_minimum(COSTOS, N_QUBITS, seed=s)[0] == OPTIMO for s in range(20))
    assert aciertos >= 18


def test_reporta_llamadas_al_oraculo():  # CA-05.2
    indice, costo, llamadas = grover_minimum(COSTOS, N_QUBITS, seed=0)
    assert 0 < llamadas <= max_oracle_calls(N_QUBITS) + 6
    assert costo == COSTOS[indice]


def test_nunca_devuelve_estados_invalidos():  # CA-03.2
    for s in range(5):
        indice, _, _ = grover_minimum(COSTOS, N_QUBITS, seed=s)
        assert 0 <= indice < 24
