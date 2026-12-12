#!/usr/bin/env python3
"""Analiza un CSV de evaluaciones de respuestas de IA y genera un resumen.

Uso:
    python3 src/analizar_evaluaciones.py data/evaluaciones_ejemplo.csv
    python3 src/analizar_evaluaciones.py archivo.csv -o docs/reporte.md --umbral 2

Solo usa la biblioteca estándar de Python (3.9 o superior).
"""

import argparse
import csv
import sys
from pathlib import Path

DIMENSIONES = {
    "exactitud": "Exactitud",
    "utilidad": "Utilidad",
    "seguimiento_instrucciones": "Seguimiento de instrucciones",
    "naturalidad_espanol": "Naturalidad del español",
    "seguridad": "Seguridad",
    "personalizacion": "Personalización",
}
COLUMNA_GLOBAL = "nota_global"
NOTA_MINIMA = 1
NOTA_MAXIMA = 5


class ErrorDatos(Exception):
    """Error en el formato o contenido del CSV."""


def leer_evaluaciones(ruta):
    """Lee el CSV y devuelve una lista de diccionarios, uno por evaluación."""
    ruta = Path(ruta)
    if not ruta.is_file():
        raise ErrorDatos(f"No se encontró el archivo: {ruta}")

    with ruta.open(encoding="utf-8-sig", newline="") as archivo:
        lector = csv.DictReader(archivo)
        columnas = lector.fieldnames or []
        faltantes = [c for c in ["id", *DIMENSIONES, COLUMNA_GLOBAL] if c not in columnas]
        if faltantes:
            raise ErrorDatos("Faltan columnas obligatorias: " + ", ".join(faltantes))
        filas = list(lector)

    if not filas:
        raise ErrorDatos("El archivo no tiene evaluaciones.")

    evaluaciones = []
    for numero, fila in enumerate(filas, start=2):  # la fila 1 es el encabezado
        evaluacion = {"id": (fila.get("id") or "").strip() or f"fila {numero}",
                      "comentario": (fila.get("comentario") or "").strip()}
        for columna in [*DIMENSIONES, COLUMNA_GLOBAL]:
            evaluacion[columna] = convertir_nota(fila.get(columna), columna, numero)
        evaluaciones.append(evaluacion)
    return evaluaciones


def convertir_nota(valor, columna, numero_fila):
    """Convierte el texto de una celda en un entero de 1 a 5, o None si está vacía."""
    texto = (valor or "").strip()
    if texto == "" or texto.upper() in {"N/A", "NA"}:
        return None
    try:
        nota = int(texto)
    except ValueError:
        raise ErrorDatos(
            f"Fila {numero_fila}, columna '{columna}': '{texto}' no es un número entero."
        ) from None
    if not NOTA_MINIMA <= nota <= NOTA_MAXIMA:
        raise ErrorDatos(
            f"Fila {numero_fila}, columna '{columna}': la nota {nota} está fuera del rango 1 a 5."
        )
    return nota


def promedios_por_dimension(evaluaciones):
    """Devuelve, por columna, el promedio y cuántas notas se usaron (ignora las vacías)."""
    resultado = {}
    for columna in [*DIMENSIONES, COLUMNA_GLOBAL]:
        notas = [e[columna] for e in evaluaciones if e[columna] is not None]
        promedio = sum(notas) / len(notas) if notas else None
        resultado[columna] = {"promedio": promedio, "cantidad": len(notas)}
    return resultado


def buscar_notas_bajas(evaluaciones, umbral=2):
    """Devuelve las evaluaciones que tienen alguna nota menor o igual al umbral."""
    alertas = []
    for e in evaluaciones:
        bajas = [
            (columna, e[columna])
            for columna in [*DIMENSIONES, COLUMNA_GLOBAL]
            if e[columna] is not None and e[columna] <= umbral
        ]
        if bajas:
            alertas.append({"id": e["id"], "notas_bajas": bajas, "comentario": e["comentario"]})
    return alertas


def nombre_columna(columna):
    return "Nota global" if columna == COLUMNA_GLOBAL else DIMENSIONES[columna]


def generar_reporte(evaluaciones, umbral=2, origen=""):
    """Construye el reporte en Markdown como texto."""
    promedios = promedios_por_dimension(evaluaciones)
    alertas = buscar_notas_bajas(evaluaciones, umbral)

    lineas = ["# Reporte de evaluaciones de respuestas de IA", ""]
    if origen:
        lineas += [f"Archivo analizado: `{origen}`", ""]
    lineas += [f"Evaluaciones analizadas: **{len(evaluaciones)}**", ""]

    lineas += ["## Promedio por dimensión", "",
               "| Dimensión | Promedio | Notas registradas |",
               "|---|---|---|"]
    for columna, datos in promedios.items():
        promedio = f"{datos['promedio']:.2f}" if datos["promedio"] is not None else "Sin datos"
        lineas.append(f"| {nombre_columna(columna)} | {promedio} | {datos['cantidad']} |")
    lineas.append("")

    lineas += [f"## Evaluaciones con notas menores o iguales a {umbral}", ""]
    if not alertas:
        lineas += ["No se encontraron notas bajas.", ""]
    else:
        lineas += ["| ID | Notas bajas | Comentario |", "|---|---|---|"]
        for a in alertas:
            detalle = "; ".join(f"{nombre_columna(c)}: {n}" for c, n in a["notas_bajas"])
            comentario = a["comentario"].replace("|", "\\|")
            lineas.append(f"| {a['id']} | {detalle} | {comentario} |")
        lineas.append("")
    return "\n".join(lineas)


def resumen_consola(evaluaciones, umbral=2):
    """Texto corto para mostrar en la terminal."""
    promedios = promedios_por_dimension(evaluaciones)
    alertas = buscar_notas_bajas(evaluaciones, umbral)
    lineas = [f"Evaluaciones analizadas: {len(evaluaciones)}", "", "Promedio por dimensión:"]
    for columna, datos in promedios.items():
        promedio = f"{datos['promedio']:.2f}" if datos["promedio"] is not None else "sin datos"
        lineas.append(f"  - {nombre_columna(columna)}: {promedio} ({datos['cantidad']} notas)")
    lineas += ["", f"Evaluaciones con alguna nota <= {umbral}: {len(alertas)}"]
    for a in alertas:
        detalle = "; ".join(f"{nombre_columna(c)} {n}" for c, n in a["notas_bajas"])
        lineas.append(f"  - {a['id']}: {detalle}")
    return "\n".join(lineas)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Analiza un CSV de evaluaciones de respuestas de IA."
    )
    parser.add_argument("csv", help="Ruta del archivo CSV de evaluaciones")
    parser.add_argument("-o", "--salida", default="reporte.md",
                        help="Ruta del reporte Markdown (por defecto: reporte.md)")
    parser.add_argument("-u", "--umbral", type=int, default=2,
                        help="Nota máxima que se considera baja (por defecto: 2)")
    args = parser.parse_args(argv)

    if not NOTA_MINIMA <= args.umbral <= NOTA_MAXIMA:
        print("Error: el umbral debe estar entre 1 y 5.", file=sys.stderr)
        return 1

    try:
        evaluaciones = leer_evaluaciones(args.csv)
    except ErrorDatos as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    print(resumen_consola(evaluaciones, args.umbral))
    salida = Path(args.salida)
    if salida.parent != Path(""):
        salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(generar_reporte(evaluaciones, args.umbral, args.csv), encoding="utf-8")
    print(f"\nReporte guardado en: {salida}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
