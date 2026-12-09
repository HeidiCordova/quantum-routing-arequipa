"""Codificación de rutas (permutaciones de clientes) en estados de n qubits.

Responsable: Heidi. Cubre HU-03 (CA-03.1, CA-03.2) y la decisión AD-03.

Los clientes se numeran 1..n_clients (el 0 es el depósito). Cada ruta es una
permutación de los clientes y se identifica con un índice 0..n!-1 usando el
código de Lehmer (sistema factorial). Con 4 clientes hay 24 rutas, que se
guardan en 5 qubits; los índices 24..31 no corresponden a ninguna ruta.
"""

from math import ceil, factorial, log2


def n_routes(n_clients: int) -> int:
    """Número de rutas posibles: n!"""
    return factorial(n_clients)


def n_qubits(n_clients: int) -> int:
    """Qubits necesarios para guardar los índices 0..n!-1."""
    return max(1, ceil(log2(n_routes(n_clients))))


def is_valid_index(index: int, n_clients: int) -> bool:
    """True si el índice corresponde a una ruta (0 <= index < n!)."""
    return 0 <= index < n_routes(n_clients)


def index_to_route(index: int, n_clients: int) -> tuple[int, ...]:
    """Convierte un índice 0..n!-1 en una ruta (tupla de clientes 1..n).

    Ejemplo con 4 clientes: 0 -> (1, 2, 3, 4) y 23 -> (4, 3, 2, 1).
    """
    if not is_valid_index(index, n_clients):
        raise ValueError(f"Índice {index} inválido para {n_clients} clientes")
    remaining = list(range(1, n_clients + 1))
    route = []
    for pos in range(n_clients - 1, -1, -1):
        digit, index = divmod(index, factorial(pos))
        route.append(remaining.pop(digit))
    return tuple(route)


def route_to_index(route) -> int:
    """Inverso de index_to_route: devuelve el índice de una ruta."""
    n_clients = len(route)
    if sorted(route) != list(range(1, n_clients + 1)):
        raise ValueError(f"Ruta inválida: {route}")
    remaining = list(range(1, n_clients + 1))
    index = 0
    for pos, client in enumerate(route):
        digit = remaining.index(client)
        index += digit * factorial(n_clients - 1 - pos)
        remaining.pop(digit)
    return index


def index_to_bitstring(index: int, n_clients: int) -> str:
    """Índice como cadena de bits (orden de Qiskit: el qubit 0 es el bit de la derecha)."""
    return format(index, f"0{n_qubits(n_clients)}b")
