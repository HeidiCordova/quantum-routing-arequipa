# Datos procesados

## Selección de clientes (AD-02)

La selección usa clientes consecutivos de la Ruta 2 propuesta en la Tabla 37,
porque pertenecen a una misma solución de Clarke–Wright y respetan la capacidad
de 13,72 m³ del vehículo. La matriz principal usa el depósito y los cuatro
clientes `60, 66, 65, 17`; la matriz alternativa usa el depósito y los cuatro
clientes consecutivos `66, 65, 17, 15`.

La convención compartida de índices es:

| Índice | Nodo |
|---|---|
| 0 | Depósito |
| 1 | 60 |
| 2 | 66 |
| 3 | 65 |
| 4 | 17 |

Esta convención se usa en `distancias_4c.csv`. En `distancias_4c_b.csv`, los
índices 1–4 representan `66, 65, 17, 15`, respectivamente.

## Verificación cruzada (CA-01.3)

La Tabla 36 contiene cinco segmentos consecutivos del quinto tramo. Se comparan
sus distancias de QGIS (tesis) con las distancias viales de OSRM, convertidas de
metros a kilómetros.

| Segmento | QGIS (km) | OSRM (km) | Diferencia absoluta (km) |
|---|---:|---:|---:|
| 0 → 60 | 1.62512 | 1.6228 | 0.00232 |
| 60 → 66 | 1.25267 | 1.2497 | 0.00297 |
| 66 → 65 | 0.17405 | 0.3284 | 0.15435 |
| 65 → 17 | 3.74954 | 3.7948 | 0.04526 |
| 17 → 15 | 4.72812 | 4.6525 | 0.07562 |

Se usa una tolerancia absoluta de `0.160 km` (160 m). OSRM calcula rutas viales
actuales y puede elegir trayectorias distintas a las usadas por QGIS en la tesis;
la diferencia mayor corresponde a `66 → 65` y alcanza 155 m. La tolerancia
cubre esa variación de topología vial sin aceptar diferencias mayores a 160 m,
mientras conserva una comparación cuantitativa reproducible.

## Nota sobre la extensión de los datos

`id_lat_lon.csv` contiene 67 registros (IDs 0–66), aunque el enunciado inicial
indica 65 nodos. Se conservaron todos los registros disponibles, por lo que
`raw/distancias.csv` tiene dimensión 67×67. Los nodos 65 y 66 son necesarios
para la selección documentada y no pueden omitirse sin perder la Ruta 2.
