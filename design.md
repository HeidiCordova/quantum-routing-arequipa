# Diseño: optimización de rutas de reparto en Arequipa con Grover

> Estado: borrador v0.1 (9 dic 2026) · Responsable: Heidi Córdova

## 1. Visión general

```mermaid
flowchart LR
    A[Tesis UCSM<br/>Anexos 2 y 4] --> B[data.py<br/>matriz 5x5]
    B --> C[classical.py<br/>fuerza bruta + Clarke–Wright]
    B --> D[encoding.py<br/>24 rutas → 5 qubits]
    D --> E[grover.py<br/>oráculo + difusor + mínimo]
    C --> F[compare.py<br/>tabla y gráficos]
    E --> F
    F --> G[notebook + informe]
```

El cálculo de costos de las 24 rutas es clásico (es barato con 4 clientes). Grover busca
sobre los índices de ruta usando un oráculo que marca las rutas con costo menor a un umbral,
y el umbral baja en cada ronda hasta quedarse con el mínimo.

## 2. Decisiones de arquitectura

| ID | Decisión | Alternativas consideradas | Motivo |
|---|---|---|---|
| AD-01 | **1 vehículo, depósito + 4 clientes** (4! = 24 rutas, 5 qubits) | 5 clientes (120 rutas, 7 qubits); 2 vehículos | Cabe holgado en el simulador y en una semana. 5 clientes queda como extensión opcional. |
| AD-02 | **Clientes tomados de una misma ruta de la tesis** (un vehículo de la solución Clarke–Wright) | Clientes al azar; los 4 más cercanos al depósito | Respeta la capacidad de 13,72 m³ y permite comparar con lo reportado en la tesis. A confirmar con los datos. |
| AD-03 | **Codificación por índice de permutación** (código de Lehmer) en un registro binario | Codificación one-hot de ciudad×posición (16 qubits) | Usa el mínimo de qubits. Los estados 24..31 se declaran inválidos. |
| AD-04 | **Oráculo de fase a partir de costos precomputados**: marca los índices con costo < umbral | Oráculo con aritmética cuántica (sumadores y comparador) | Es implementable en una semana. Limitación explícita: el costo se calcula clásicamente, así que no hay ventaja real; el informe lo discute (CA-06.3). |
| AD-05 | **Búsqueda de mínimo Dürr–Høyer** con número de iteraciones aleatorio (BBHT) cuando no se conoce M | Iteraciones fijas con M conocido | No requiere saber cuántas rutas hay bajo el umbral. |
| AD-06 | **Stack:** Python ≥ 3.10, Qiskit, qiskit-aer, numpy, pandas, matplotlib, pytest, Jupyter | Cirq, PennyLane | Qiskit es el pedido por el docente y el más documentado. |
| AD-07 | **Simulador sin ruido** (`AerSimulator`), semillas fijas | Modelo de ruido de un backend IBM | Aísla el comportamiento del algoritmo. Ruido queda como extensión. |
| AD-08 | **Lógica en `src/qroute/`, notebook solo orquesta** | Todo en el notebook | Permite pruebas con pytest y revisión por PR. |
| AD-09 | **Métrica de costo computacional: llamadas al oráculo vs. evaluaciones de ruta** | Tiempo de reloj | Simular un circuito cuántico en una laptop es más lento que evaluar 24 rutas; el tiempo no refleja la complejidad. |
| AD-10 | **Flujo Git:** `main` protegida, ramas `feat/*`, PR con plantilla, CODEOWNERS, CI con pytest | Commits directos a main | Trazabilidad requisito → código → prueba (RNF-04). |

## 3. Módulos

| Módulo | Funciones principales | HU | Responsable |
|---|---|---|---|
| `data.py` | `load_distance_matrix()` | HU-01 | Integrante 2 |
| `classical.py` | `route_cost()`, `brute_force()`, `clarke_wright()` | HU-02 | Integrante 2 |
| `encoding.py` | `index_to_route()`, `route_to_index()` | HU-03 | Heidi |
| `grover.py` | `build_oracle()`, `grover_search()`, `grover_minimum()` | HU-04, HU-05 | Heidi |
| `compare.py` | `comparison_table()`, gráficos | HU-06 | Integrante 3 |
| `notebooks/`, `docs/` | notebook, informe, diapositivas | HU-07 | Integrantes 3 y 4 |

## 4. Relación con la Ingeniería de Software Cuántica

- **Cap. 1 (Combarro):** qubits, superposición, compuertas, medición y el algoritmo de Grover son la base de HU-03 a HU-05.
- **Cap. 2 (Piattini y Murillo):** el panorama de la ISC y el Manifiesto de Talavera justifican el enfoque de este repo: requisitos y trazabilidad explícitos, pruebas automáticas sobre software cuántico, solución híbrida clásico-cuántica y reutilización (lógica en un paquete, no en el notebook).

## 5. Roles

| Integrante | Rol |
|---|---|
| Heidi Córdova | Líder y analista de requisitos (dueña del repo, revisa y aprueba PRs) + desarrolladora cuántica (codificación, oráculo, Grover) |
| Integrante 2 | Datos de la tesis y solución clásica (Clarke–Wright, fuerza bruta) |
| Integrante 3 | Comparación, gráficos y notebook principal |
| Integrante 4 | Informe final y diapositivas |

## 6. Plan de 7 días

| Día | Fecha | Entregable | Responsable | HU |
|---|---|---|---|---|
| 1 | mié 9 dic | Repo, `requirements.md`, `design.md`, CI | Heidi | — |
| 2 | jue 10 dic | Datos en `data/`, `data.py` + T01/T02; `encoding.py` + T05 | Int. 2, Heidi | HU-01, HU-03 |
| 3 | vie 11 dic | `classical.py` + T03/T04; oráculo y Grover + T06 | Int. 2, Heidi | HU-02, HU-04 |
| 4 | sáb 12 dic | `grover_minimum()` + T07; borrador del marco teórico | Heidi, Int. 4 | HU-05, HU-07 |
| 5 | dom 13 dic | `compare.py`, notebook completo, gráficos + T08/T09 | Int. 3 | HU-06, HU-07 |
| 6 | lun 14 dic | Informe final y diapositivas + T10 | Int. 4 (todos revisan) | HU-07 |
| 7 | mar 15 dic | Ensayo de la exposición, matriz de trazabilidad al 100 %, entrega | Todos | — |

## 7. Riesgos

| Riesgo | Mitigación |
|---|---|
| Los anexos de la tesis vienen como imagen y cuesta extraer la matriz | Transcribir solo la submatriz 5×5 y verificar 5 valores (CA-01.3) |
| Grover no converge al mínimo en algunas corridas | Dürr–Høyer repite rondas; se mide la tasa de éxito en 20 corridas (CA-05.1) |
| Diferencias de versión de Qiskit entre integrantes | `requirements.txt` con rangos y CI como referencia |
| Se cuestiona la "ventaja" cuántica con oráculo precomputado | Se declara como limitación (AD-04) y se discute en el informe |
