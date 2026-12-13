# Requisitos: optimización de rutas de reparto en Arequipa con Grover

> Trabajo N.º 17 · Opción 3 (caso de estudio) · UNSA 2026
> Responsable del documento: Heidi Córdova (analista de requisitos)
> Estado: borrador v0.1 (9 dic 2026)

## 1. Contexto y alcance

Una empresa de última milla de Arequipa reparte pedidos desde un depósito en Yanahuara con
2 vehículos de 13,72 m³ (tesis UCSM 2026). La tesis resuelve el ruteo con la heurística de
ahorros de Clarke–Wright. Este proyecto toma un subconjunto real de esos datos y evalúa si el
algoritmo de Grover, ejecutado en el simulador Aer de Qiskit, encuentra la ruta mínima y cómo
se compara con las soluciones clásicas.

**Dentro del alcance:** 1 vehículo, depósito + 4 clientes (24 rutas, 5 qubits), simulador sin
ruido, notebook reproducible, informe y diapositivas.

**Fuera del alcance:** hardware cuántico real, ventanas de tiempo, múltiples vehículos en el
circuito cuántico, interfaz gráfica, despliegue.

## 2. Actores

| Actor | Necesidad |
|---|---|
| Planificador de rutas (usuario del caso) | Conocer la ruta más corta para el reparto del día |
| Equipo de investigación (nosotros) | Comparar Grover con métodos clásicos con datos reales |
| Docente | Evaluar la aplicación de Ingeniería de Software Cuántica y la trazabilidad |

## 3. Épicas e historias de usuario

### E1. Datos y línea base clásica

**HU-01. Cargar datos reales de la tesis**
*Como* equipo de investigación, *quiero* cargar la matriz de distancias del Anexo 4 y las
coordenadas del Anexo 2, *para* trabajar con distancias reales de Arequipa.

- **CA-01.1** La matriz cargada es cuadrada, tiene diagonal cero y valores no negativos; el índice 0 es el depósito de Yanahuara.
- **CA-01.2** El subconjunto de 4 clientes está documentado en `data/processed/README.md` con el criterio de selección (AD-02).
- **CA-01.3** Al menos 5 distancias de la submatriz coinciden con el Anexo 4 de la tesis (verificación cruzada).

**HU-02. Obtener la solución clásica**
*Como* equipo de investigación, *quiero* resolver el caso con fuerza bruta y con Clarke–Wright,
*para* tener el óptimo exacto y la línea base que usa la tesis.

- **CA-02.1** La fuerza bruta evalúa las 24 rutas y devuelve la de menor costo junto con el número de evaluaciones.
- **CA-02.2** Clarke–Wright devuelve una ruta válida: sale y vuelve al depósito y visita cada cliente exactamente una vez.
- **CA-02.3** Se reporta la diferencia (km y %) entre Clarke–Wright y el óptimo.

### E2. Solución cuántica

**HU-03. Codificar rutas en qubits**
*Como* desarrolladora cuántica, *quiero* asociar cada ruta a un estado de la base computacional,
*para* que Grover pueda buscar sobre el espacio de rutas.

- **CA-03.1** La codificación es biyectiva entre los índices 0..23 y las 24 permutaciones de 4 clientes.
- **CA-03.2** Los estados 24..31 (sobrantes de 5 qubits) se tratan como inválidos y nunca se marcan.

**HU-04. Construir el oráculo y el circuito de Grover**
*Como* desarrolladora cuántica, *quiero* un oráculo de fase y un difusor en Qiskit,
*para* amplificar la probabilidad de las rutas marcadas.

- **CA-04.1** El oráculo invierte la fase solo de los estados marcados (verificado con `Statevector`).
- **CA-04.2** Con 1 estado marcado entre 32 y ⌊π/4·√(N/M)⌋ = 4 iteraciones, la probabilidad de medir el estado marcado es ≥ 0,90.
- **CA-04.3** El circuito corre en `AerSimulator` con semilla fija y da resultados reproducibles.

**HU-05. Buscar la ruta mínima con Grover**
*Como* planificador de rutas, *quiero* que Grover encuentre la ruta más corta,
*para* compararla con la solución clásica.

- **CA-05.1** La búsqueda de mínimo (umbral iterativo, Dürr–Høyer) devuelve la misma ruta que la fuerza bruta en al menos 18 de 20 corridas con semillas distintas.
- **CA-05.2** Cada corrida reporta el número de llamadas al oráculo.

### E3. Comparación y entrega

**HU-06. Comparar resultados**
*Como* docente, *quiero* ver una comparación clara entre Grover y los métodos clásicos,
*para* evaluar ventajas y limitaciones.

- **CA-06.1** Hay una tabla con: método, ruta, distancia (km), error vs. óptimo, evaluaciones o llamadas al oráculo, qubits y profundidad del circuito.
- **CA-06.2** Se generan al menos 2 gráficos (histograma de mediciones de Grover y barras de distancia por método) guardados en `evidence/`.
- **CA-06.3** El informe discute la complejidad O(√N) frente a O(N) y las limitaciones del oráculo con costos precomputados (AD-04).

**HU-07. Entregar notebook, informe y diapositivas**
*Como* docente, *quiero* un entregable reproducible y documentado,
*para* evaluar el trabajo.

- **CA-07.1** `notebooks/caso_arequipa.ipynb` se ejecuta de principio a fin sin errores en un entorno limpio.
- **CA-07.2** `docs/informe-final.md` incluye el marco teórico (caps. 1 y 2 del libro *Quantum Software Engineering*), metodología, resultados y conclusiones.
- **CA-07.3** Las diapositivas resumen problema, modelo, resultados y conclusiones en ≤ 12 láminas.

## 4. Requisitos no funcionales

| ID | Requisito | Cómo se verifica |
|---|---|---|
| RNF-01 | **Reproducibilidad:** semillas fijas y dependencias en `requirements.txt` | T06, T09 |
| RNF-02 | **Rendimiento:** el notebook completo corre en < 2 min en una laptop | T09 (tiempo anotado en evidencia) |
| RNF-03 | **Calidad:** la CI ejecuta pytest en cada PR y debe pasar en verde | Badge / pestaña Actions |
| RNF-04 | **Trazabilidad:** cada PR indica las HU/CA y pruebas que cubre | Plantilla de PR, revisión |
| RNF-05 | **Transparencia:** todo uso de IA queda registrado | `AI_USAGE.md` |

## 5. Definición de terminado (DoD)

Una historia está terminada cuando:

1. Su código está en `src/qroute/` (no solo en el notebook) y tiene docstrings.
2. Sus pruebas automáticas pasan localmente y en la CI.
3. Sus evidencias están en `evidence/` con el ID de la prueba.
4. Entró a `main` por PR aprobado por la líder, con la plantilla de trazabilidad llena.
5. La matriz de la sección 6 está actualizada (estado ✅).
6. Si se usó IA, está registrado en `AI_USAGE.md`.

## 6. Pruebas y matriz de trazabilidad

Tipo: **A** = automática (pytest), **M** = manual con evidencia.

| Prueba | Descripción | Tipo | CA cubiertos | Evidencia | Estado |
|---|---|---|---|---|---|
| T00 | Paquete importable, Qiskit/Aer instalados | A | RNF-03 | CI | ✅ |
| T01 | Matriz válida y coincide con Anexo 4 | A + M | CA-01.1, CA-01.3 | [`clientes.csv`](data/raw/clientes.csv), [`distancias.csv`](data/raw/distancias.csv), [`distancias_4c.csv`](data/processed/distancias_4c.csv), [`test_t01_matriz.py`](tests/test_t01_matriz.py), [`T01_matriz.png`](evidence/T01_matriz.png) | ✅ |
| T02 | Selección de clientes documentada | M | CA-01.2 | [`README.md`](data/processed/README.md) (verificación manual completada) | ✅ |
| T03 | Fuerza bruta evalúa 24 rutas y halla el óptimo | A | CA-02.1 | [`T03_fuerza_bruta.txt`](evidence/T03_fuerza_bruta.txt) | ✅ |
| T04 | Clarke–Wright devuelve ruta válida y su brecha vs. óptimo | A | CA-02.2, CA-02.3 | [`T04_cw.txt`](evidence/T04_cw.txt) | ✅ |
| T05 | Codificación biyectiva, estados 24..31 inválidos | A | CA-03.1, CA-03.2 | pytest `tests/test_t05_encoding.py` | ✅ |
| T06 | Oráculo invierte fase; amplificación ≥ 0,90 reproducible | A | CA-04.1, CA-04.2, CA-04.3 | [`T06_histograma.png`](evidence/T06_histograma.png) (P = 0,999) | ✅ |
| T07 | Grover-mínimo = fuerza bruta en ≥ 18/20 corridas | A | CA-05.1, CA-05.2 | [`T07_corridas.csv`](evidence/T07_corridas.csv) (20/20, costos de prueba) | ✅ |
| T08 | Tabla y gráficos de comparación | A + M | CA-06.1, CA-06.2 | `T08_tabla.csv`, `T08_barras.png` | ⬜ |
| T09 | Notebook se ejecuta completo en < 2 min | A | CA-07.1, RNF-01, RNF-02 | `T09_ejecucion.txt` | ⬜ |
| T10 | Revisión del informe y diapositivas | M | CA-06.3, CA-07.2, CA-07.3 | checklist en PR | ⬜ |

**Cobertura:** los 19 criterios de aceptación tienen al menos una prueba asignada.
El detalle de pasos y datos de entrada de cada prueba está en `docs/PLAN_PRUEBAS.md`.
