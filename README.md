# Analizador de evaluaciones de IA

![Licencia: MIT](https://img.shields.io/badge/licencia-MIT-blue.svg)
![Python: 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)
![Dependencias: ninguna](https://img.shields.io/badge/dependencias-solo%20biblioteca%20est%C3%A1ndar-brightgreen.svg)

Cuando tenía armada la rúbrica de [evaluacion-respuestas-ia-es](https://github.com/isaacebanks/evaluacion-respuestas-ia-es), quise practicar cómo resumir varias evaluaciones sin hacerlo a mano en una hoja de cálculo. Este script lee el CSV de evaluaciones, calcula el promedio de cada dimensión, marca las evaluaciones con notas bajas y escribe un reporte en Markdown.

Es un proyecto de práctica de primer año de Ingeniería en Sistemas. El CSV incluido usa las mismas seis evaluaciones de ejemplo de mi otro repositorio, que son casos ilustrativos y no datos reales.

## Contenido

- [Estructura](#estructura)
- [Requisitos](#requisitos)
- [Uso](#uso)
- [Formato de entrada](#formato-de-entrada)
- [Qué hace el script](#qué-hace-el-script)
- [Salida de ejemplo](#salida-de-ejemplo)
- [Pruebas](#pruebas)
- [Posibles mejoras](#posibles-mejoras)
- [English summary](#english-summary)
- [Licencia](#licencia)

## Estructura

```
analizador-evaluaciones-ia/
├── README.md
├── LICENSE
├── src/
│   └── analizar_evaluaciones.py
├── data/
│   └── evaluaciones_ejemplo.csv
├── docs/
│   └── reporte_ejemplo.md
└── tests/
    └── test_analizar_evaluaciones.py
```

## Requisitos

Python 3.9 o superior. No hay que instalar nada más, porque solo se usa la biblioteca estándar (`csv`, `argparse`, `pathlib`).

## Uso

Desde la raíz del repositorio:

```bash
python3 src/analizar_evaluaciones.py data/evaluaciones_ejemplo.csv
```

Por defecto el reporte se guarda como `reporte.md` en la carpeta actual. Se puede cambiar el nombre y el umbral de nota baja:

```bash
python3 src/analizar_evaluaciones.py data/evaluaciones_ejemplo.csv -o docs/mi_reporte.md --umbral 3
```

| Opción | Descripción | Valor por defecto |
|---|---|---|
| `-o`, `--salida` | Ruta del reporte Markdown | `reporte.md` |
| `-u`, `--umbral` | Nota máxima que se considera baja (1 a 5) | `2` |

Si el archivo no existe, faltan columnas o hay una nota que no es un entero entre 1 y 5, el script muestra un mensaje de error que indica la fila y la columna, y termina con código 1.

## Formato de entrada

El CSV debe tener estas columnas:

```
id,prompt,respuesta,exactitud,utilidad,seguimiento_instrucciones,naturalidad_espanol,seguridad,personalizacion,nota_global,comentario
```

Las notas van de 1 a 5. Una celda vacía o con `N/A` significa que la dimensión no aplica y no se cuenta en el promedio.

## Qué hace el script

1. Lee el CSV y valida cada nota.
2. Calcula el promedio de cada dimensión y de la nota global, ignorando las celdas vacías, y muestra cuántas notas se usaron en cada promedio.
3. Busca las evaluaciones que tienen alguna nota menor o igual al umbral.
4. Imprime un resumen en la terminal y guarda el reporte en Markdown.

## Salida de ejemplo

Con el archivo de ejemplo, la terminal muestra:

```
Evaluaciones analizadas: 6

Promedio por dimensión:
  - Exactitud: 3.83 (6 notas)
  - Utilidad: 3.83 (6 notas)
  - Seguimiento de instrucciones: 4.00 (6 notas)
  - Naturalidad del español: 3.83 (6 notas)
  - Seguridad: 3.00 (2 notas)
  - Personalización: 4.00 (2 notas)
  - Nota global: 3.17 (6 notas)

Evaluaciones con alguna nota <= 2: 4
  - EJ-02: Seguimiento de instrucciones 2
  - EJ-03: Naturalidad del español 2
  - EJ-04: Exactitud 2; Utilidad 2; Seguridad 1; Nota global 1
  - EJ-06: Exactitud 2; Nota global 2
```

El reporte completo generado está en [docs/reporte_ejemplo.md](docs/reporte_ejemplo.md).

## Pruebas

```bash
python3 -m unittest discover -s tests -v
```

Las pruebas cubren la lectura del CSV, las celdas vacías, las notas inválidas, el cálculo de promedios, la búsqueda de notas bajas y la ejecución desde la línea de comandos.

## Posibles mejoras

- Exportar también el resumen a CSV.
- Mostrar la distribución de notas (cuántos 1, cuántos 2, etc.) por dimensión.
- Comparar dos archivos de evaluaciones, por ejemplo de dos asistentes distintos.

## English summary

A small command-line tool, written with the Python standard library only, that reads a CSV of AI-response evaluations (same format as my rubric repository), computes the average score per dimension while ignoring blank or N/A cells, flags evaluations with scores at or below a threshold, and writes a Markdown report. It includes sample data (illustrative practice examples), a sample report, and unit tests run with `unittest`.

## Licencia

MIT. Ver [LICENSE](LICENSE).
