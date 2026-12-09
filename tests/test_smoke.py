"""T00: el paquete se importa y Qiskit/Aer están instalados."""


def test_package_imports():
    import qroute

    assert qroute.__version__


def test_qiskit_aer_available():
    from qiskit import QuantumCircuit
    from qiskit_aer import AerSimulator

    qc = QuantumCircuit(1)
    qc.h(0)
    qc.measure_all()
    counts = AerSimulator().run(qc, shots=100, seed_simulator=1).result().get_counts()
    assert sum(counts.values()) == 100


def test_route_cost_simple():
    from qroute.classical import route_cost

    dist = [[0, 1, 2], [1, 0, 3], [2, 3, 0]]
    assert route_cost([1, 2], dist) == 1 + 3 + 2
