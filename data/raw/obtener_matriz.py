"""Genera la matriz completa de distancias viales desde coordenadas."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from urllib.parse import quote
from urllib.request import urlopen

DATA_DIR = Path(__file__).resolve().parents[1]
CLIENTES_PATH = DATA_DIR / "raw" / "clientes.csv"
OUTPUT_PATH = DATA_DIR / "raw" / "distancias.csv"
PROCESSED_DIR = DATA_DIR / "processed"
OSRM_URL = "http://router.project-osrm.org/table/v1/driving/{coordinates}?annotations=distance"
SUBMATRICES = {
    "distancias_4c.csv": ["0", "60", "66", "65", "17"],
    "distancias_4c_b.csv": ["0", "66", "65", "17", "15"],
    "distancias_5c.csv": ["0", "60", "66", "65", "17", "15"],
}


def load_clients(path: Path = CLIENTES_PATH) -> list[dict[str, str]]:
    """Carga clientes y valida las columnas necesarias."""
    with path.open(encoding="utf-8", newline="") as source:
        reader = csv.DictReader(source)
        if reader.fieldnames != ["id", "lat", "lon"]:
            raise ValueError("clientes.csv debe contener las columnas id,lat,lon")
        return list(reader)


def fetch_distances(clients: list[dict[str, str]]) -> list[list[float]]:
    """Consulta OSRM y devuelve distancias en kilómetros."""
    coordinates = ";".join(
        f"{client['lon']},{client['lat']}" for client in clients
    )
    url = OSRM_URL.format(coordinates=quote(coordinates, safe=";,"))

    with urlopen(url, timeout=60) as response:
        payload = json.load(response)

    if payload.get("code") != "Ok":
        raise RuntimeError(f"OSRM respondió con código {payload.get('code')!r}")

    distances = payload.get("distances")
    if not isinstance(distances, list) or len(distances) != len(clients):
        raise RuntimeError("OSRM devolvió una matriz con dimensiones inesperadas")

    matrix = []
    for row in distances:
        if not isinstance(row, list) or len(row) != len(clients):
            raise RuntimeError("OSRM devolvió una fila con dimensiones inesperadas")
        matrix.append([round(distance / 1000.0, 4) for distance in row])
    return matrix


def write_matrix(
    clients: list[dict[str, str]],
    distances: list[list[float]],
    path: Path = OUTPUT_PATH,
) -> None:
    """Escribe una matriz con IDs en fila y columna."""
    ids = [client["id"] for client in clients]
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as target:
        writer = csv.writer(target)
        writer.writerow([""] + ids)
        for node_id, row in zip(ids, distances, strict=True):
            writer.writerow([node_id] + row)


def write_submatrices(
    clients: list[dict[str, str]],
    distances: list[list[float]],
) -> None:
    """Extrae las submatrices documentadas desde la matriz completa."""
    ids = [client["id"] for client in clients]
    index_by_id = {node_id: index for index, node_id in enumerate(ids)}

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    for filename, selected_ids in SUBMATRICES.items():
        indexes = [index_by_id[node_id] for node_id in selected_ids]
        with (PROCESSED_DIR / filename).open(
            "w", encoding="utf-8", newline=""
        ) as target:
            writer = csv.writer(target)
            writer.writerow([""] + selected_ids)
            for row_index, node_id in zip(indexes, selected_ids, strict=True):
                writer.writerow(
                    [node_id] + [distances[row_index][column_index] for column_index in indexes]
                )


def main() -> None:
    clients = load_clients()
    distances = fetch_distances(clients)
    write_matrix(clients, distances)
    write_submatrices(clients, distances)


if __name__ == "__main__":
    main()
