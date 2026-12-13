"""Soluciones clásicas: Clarke–Wright (línea base de la tesis) y fuerza bruta (óptimo exacto).

Responsable: Integrante 2. Cubre HU-02.
"""


from itertools import permutations


def route_cost(route, dist) -> float:
    """Costo de depósito -> route[0] -> ... -> route[-1] -> depósito."""
    nodes = [0, *route, 0]
    return float(sum(dist[a][b] for a, b in zip(nodes, nodes[1:])))


def brute_force(dist):
    """Evalúa todas las permutaciones y devuelve (mejor_ruta, costo, n_evaluaciones)."""
    clients = range(1, len(dist))
    best_route = None
    best_cost = float("inf")
    evaluations = 0

    for route in permutations(clients):
        cost = route_cost(route, dist)
        evaluations += 1
        if cost < best_cost:
            best_route = list(route)
            best_cost = cost

    return best_route, best_cost, evaluations


def clarke_wright(dist):
    """Heurística de ahorros de Clarke–Wright para un vehículo. Devuelve (ruta, costo)."""
    routes = [[client] for client in range(1, len(dist))]

    while len(routes) > 1:
        best_saving = float("-inf")
        best_merge = None

        for left_index, left_route in enumerate(routes):
            for right_index in range(left_index + 1, len(routes)):
                right_route = routes[right_index]
                for left in (left_route, left_route[::-1]):
                    for right in (right_route, right_route[::-1]):
                        saving = (
                            route_cost(left, dist)
                            + route_cost(right, dist)
                            - route_cost(left + right, dist)
                        )
                        if saving > best_saving:
                            best_saving = saving
                            best_merge = (left_index, right_index, left + right)

        left_index, right_index, merged_route = best_merge
        routes[left_index] = merged_route
        routes.pop(right_index)

    route = routes[0] if routes else []
    return route, route_cost(route, dist)
