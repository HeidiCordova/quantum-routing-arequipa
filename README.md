# quantum-routing-arequipa

Caso de estudio: **optimización de rutas de reparto en Arequipa con el algoritmo de Grover**.
Trabajo N.º 17, curso de Ingeniería de Software (UNSA, 2026). Opción 3 del docente:
aplicar Grover (Qiskit + simulador Aer) a un problema de ruteo con distancias reales y
compararlo con una solución clásica.

## Problema

Una empresa de última milla reparte pedidos desde un depósito en **Yanahuara (Arequipa)**.
Tomamos los datos de la tesis UCSM 2026 *"Modelo de optimización de rutas para mejorar la
eficiencia de distribución de pedidos en una empresa de Última Milla"* (coordenadas del
Anexo 2 y matriz de distancias del Anexo 4) y reducimos el caso a **un vehículo y 4 clientes**:
hay 4! = 24 rutas posibles, que caben en un registro de **5 qubits**.

- **Solución cuántica:** búsqueda de la ruta mínima con Grover (umbral iterativo, estilo Dürr–Høyer).
- **Solución clásica:** heurística de ahorros de Clarke–Wright (la de la tesis) y fuerza bruta como óptimo exacto.
- **Comparación:** distancia obtenida, probabilidad de éxito, llamadas al oráculo vs. evaluaciones clásicas, profundidad del circuito.

## Estructura

```
├── requirements.md          # épicas, HU, criterios de aceptación, RNF, DoD, trazabilidad
├── design.md                # decisiones AD-xx, stack, roles, plan de 7 días
├── AI_USAGE.md              # registro de uso de IA
├── data/
│   ├── raw/                 # datos tal cual de la tesis (Anexos 2 y 4)
│   └── processed/           # matriz reducida a 4 clientes
├── src/qroute/              # paquete Python
│   ├── data.py              # carga de datos y matriz de distancias
│   ├── classical.py         # Clarke–Wright y fuerza bruta
│   ├── encoding.py          # rutas ↔ estados de la base computacional
│   ├── grover.py            # oráculo, difusor y búsqueda de mínimo
│   └── compare.py           # métricas y gráficos
├── notebooks/               # notebook principal del caso de estudio
├── tests/                   # pruebas pytest (T01..Tn)
├── evidence/                # una evidencia por prueba / resultado
├── docs/
│   ├── PLAN_PRUEBAS.md
│   └── informe-final.md
└── .github/                 # plantilla de PR, CODEOWNERS, CI
```

## Cómo ejecutar

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate   |   Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
pytest
jupyter notebook notebooks/
```

## Equipo y roles

| Integrante | Rol | Entregables principales |
|---|---|---|
| Heidi Córdova | Líder y analista de requisitos (dueña del repo, revisa PRs) + desarrolladora cuántica | `requirements.md`, `design.md`, `encoding.py`, `grover.py` |
| Integrante 2 | Datos y solución clásica | `data/`, `data.py`, `classical.py` |
| Integrante 3 | Comparación y gráficos | `compare.py`, notebook, `evidence/` |
| Integrante 4 | Informe y diapositivas | `docs/informe-final.md`, diapositivas |

## Flujo de trabajo

- `main` protegida: todo entra por Pull Request revisado por la líder (ver `CODEOWNERS`).
- Ramas `feat/<tema>`, `docs/<tema>`, `test/<tema>`.
- Commits con [Conventional Commits](https://www.conventionalcommits.org/es/v1.0.0/).
- Cada PR indica qué HU / CA cubre y qué prueba lo verifica (plantilla en `.github/`).

## Marco teórico

Capítulos 1 (Combarro, *Quantum Computing Foundations*) y 2 (Piattini y Murillo,
*Quantum Software Engineering Landscape and Challenges*) de *Quantum Software Engineering*
(Serrano, Pérez-Castillo y Piattini, eds., Springer, 2022).
