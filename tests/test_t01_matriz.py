"""T01: validez y verificación cruzada de la matriz de distancias."""

from pathlib import Path

import numpy as np
import pytest

from qroute.data import load_distance_matrix

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
TOLERANCE_KM = 0.160


def test_distance_matrix_shape_diagonal_and_nonnegative():
    matrix = load_distance_matrix()

    assert matrix.shape == (5, 5)
    assert np.all(np.diag(matrix) == 0)
    assert np.all(matrix >= 0)


@pytest.mark.parametrize(
    ("matrix_contents", "message"),
    [
        ("0,1,2,3\n0,0,1,2\n1,1,0,2\n", "cuadrada"),
        ("0,1,2,3\n0,1,2,3\n1,0,1,2\n2,1,1,0\n", "diagonal"),
        ("0,1,2\n0,0,-1\n1,-1,0\n", "negativos"),
    ],
)
def test_distance_matrix_rejects_invalid_data(tmp_path, matrix_contents, message):
    path = tmp_path / "distancias.csv"
    path.write_text(matrix_contents, encoding="utf-8")

    with pytest.raises(ValueError, match=message):
        load_distance_matrix(path)


def test_distance_matrix_matches_thesis_segments():
    matrix_a = load_distance_matrix(DATA_DIR / "processed" / "distancias_4c.csv")
    matrix_b = load_distance_matrix(DATA_DIR / "processed" / "distancias_4c_b.csv")
    osrm_distances = [
        matrix_a[0, 1],
        matrix_a[1, 2],
        matrix_a[2, 3],
        matrix_a[3, 4],
        matrix_b[3, 4],
    ]
    thesis_distances = [1.62512, 1.25267, 0.17405, 3.74954, 4.72812]

    assert np.allclose(
        osrm_distances,
        thesis_distances,
        atol=TOLERANCE_KM,
        rtol=0,
    )
