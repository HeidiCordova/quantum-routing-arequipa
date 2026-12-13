# Plan de pruebas

Cada prueba se traza a criterios de aceptación de `requirements.md` (sección 6).
Las automáticas viven en `tests/` con el ID en el nombre (`test_t03_*.py`). Las evidencias
se guardan en `evidence/` con el mismo ID.

## Entorno

- Python ≥ 3.10, dependencias de `requirements.txt`, `pip install -e .`
- Simulador: `AerSimulator` sin ruido, `seed_simulator` fijo
- Comando: `pytest -v`

## Casos

| ID | Objetivo | Entrada | Pasos | Resultado esperado | CA |
|---|---|---|---|---|---|
| T00 | Entorno listo | — | `pytest tests/test_smoke.py` | 3 pruebas en verde | RNF-03 |
| T01 | Matriz válida | `data/processed/distancias_4c.csv` | Cargar con `load_distance_matrix()`; comparar 5 valores con el Anexo 4 | Matriz 5×5, diagonal 0, valores ≥ 0; los 5 valores coinciden | CA-01.1, CA-01.3 |
| T02 | Selección documentada | `data/processed/README.md` | Revisión manual | Lista de clientes y criterio (AD-02) | CA-01.2 |
| T03 | Óptimo exacto | Matriz inventada y submatrices de las rutas 1 y 2 | `brute_force(dist)` | 24 evaluaciones por matriz; ruta de costo mínimo | CA-02.1 |
| T04 | Clarke–Wright | Matriz inventada y submatrices de las rutas 1 y 2 | `clarke_wright(dist)` y comparación con T03 | Ruta válida; brecha km y % vs. T03 | CA-02.2, CA-02.3 |
| T05 | Codificación | n = 4 | Ida y vuelta para 0..23; revisar 24..31 | Biyección; 24..31 no mapean a rutas | CA-03.1, CA-03.2 |
| T06 | Oráculo y amplificación | 1 marcado en 5 qubits | Statevector tras oráculo; 4 iteraciones y 1024 shots | Solo el marcado cambia de signo; P ≥ 0,90; mismos conteos con la misma semilla | CA-04.1–04.3 |
| T07 | Mínimo con Grover | Costos de las 24 rutas | 20 corridas de `grover_minimum()` con semillas 0..19 | ≥ 18 aciertos; llamadas al oráculo registradas | CA-05.1, CA-05.2 |
| T08 | Comparación | Resultados de T03, T04, T07 | `comparison_table()` y gráficos | Tabla con todas las columnas; 2 gráficos en `evidence/` | CA-06.1, CA-06.2 |
| T09 | Notebook reproducible | Entorno limpio | `jupyter nbconvert --to notebook --execute notebooks/caso_arequipa.ipynb` | Termina sin errores en < 2 min | CA-07.1, RNF-01, RNF-02 |
| T10 | Informe y diapositivas | `docs/informe-final.md`, diapositivas | Checklist de revisión en el PR | Cumplen CA-06.3, CA-07.2, CA-07.3 | CA-06.3, CA-07.2, CA-07.3 |

## Registro de ejecución

| Fecha | Prueba | Resultado | Ejecutó | Evidencia |
|---|---|---|---|---|
| | | | | |
