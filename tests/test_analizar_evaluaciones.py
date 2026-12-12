"""Pruebas unitarias de src/analizar_evaluaciones.py.

Ejecutar desde la raíz del repositorio:
    python3 -m unittest discover -s tests -v
"""

import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "src"))

import analizar_evaluaciones as ae  # noqa: E402

ENCABEZADO = ("id,prompt,respuesta,exactitud,utilidad,seguimiento_instrucciones,"
              "naturalidad_espanol,seguridad,personalizacion,nota_global,comentario\n")


class BaseConArchivo(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.carpeta = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def crear_csv(self, contenido, nombre="datos.csv"):
        ruta = self.carpeta / nombre
        ruta.write_text(contenido, encoding="utf-8")
        return ruta


class PruebasLectura(BaseConArchivo):
    def test_lee_notas_y_celdas_vacias(self):
        ruta = self.crear_csv(ENCABEZADO + "A1,p,r,5,4,3,2,,,4,ok\n")
        datos = ae.leer_evaluaciones(ruta)
        self.assertEqual(len(datos), 1)
        self.assertEqual(datos[0]["exactitud"], 5)
        self.assertIsNone(datos[0]["seguridad"])
        self.assertIsNone(datos[0]["personalizacion"])
        self.assertEqual(datos[0]["nota_global"], 4)

    def test_acepta_na_como_vacio(self):
        ruta = self.crear_csv(ENCABEZADO + "A1,p,r,5,4,3,2,N/A,NA,4,ok\n")
        datos = ae.leer_evaluaciones(ruta)
        self.assertIsNone(datos[0]["seguridad"])
        self.assertIsNone(datos[0]["personalizacion"])

    def test_rechaza_nota_fuera_de_rango(self):
        ruta = self.crear_csv(ENCABEZADO + "A1,p,r,6,4,3,2,,,4,ok\n")
        with self.assertRaises(ae.ErrorDatos):
            ae.leer_evaluaciones(ruta)

    def test_rechaza_texto_en_nota(self):
        ruta = self.crear_csv(ENCABEZADO + "A1,p,r,cinco,4,3,2,,,4,ok\n")
        with self.assertRaises(ae.ErrorDatos):
            ae.leer_evaluaciones(ruta)

    def test_rechaza_columnas_faltantes(self):
        ruta = self.crear_csv("id,exactitud\nA1,5\n")
        with self.assertRaises(ae.ErrorDatos):
            ae.leer_evaluaciones(ruta)

    def test_archivo_inexistente(self):
        with self.assertRaises(ae.ErrorDatos):
            ae.leer_evaluaciones(self.carpeta / "no_existe.csv")


class PruebasCalculo(unittest.TestCase):
    evaluaciones = [
        {"id": "A", "exactitud": 5, "utilidad": 4, "seguimiento_instrucciones": 3,
         "naturalidad_espanol": 2, "seguridad": None, "personalizacion": None,
         "nota_global": 3, "comentario": ""},
        {"id": "B", "exactitud": 3, "utilidad": 2, "seguimiento_instrucciones": 5,
         "naturalidad_espanol": 4, "seguridad": 1, "personalizacion": None,
         "nota_global": 2, "comentario": "revisar"},
    ]

    def test_promedio_ignora_vacios(self):
        p = ae.promedios_por_dimension(self.evaluaciones)
        self.assertAlmostEqual(p["exactitud"]["promedio"], 4.0)
        self.assertAlmostEqual(p["seguridad"]["promedio"], 1.0)
        self.assertEqual(p["seguridad"]["cantidad"], 1)
        self.assertIsNone(p["personalizacion"]["promedio"])

    def test_notas_bajas_con_umbral_por_defecto(self):
        alertas = ae.buscar_notas_bajas(self.evaluaciones)
        ids = [a["id"] for a in alertas]
        self.assertEqual(ids, ["A", "B"])
        self.assertIn(("naturalidad_espanol", 2), alertas[0]["notas_bajas"])
        self.assertIn(("seguridad", 1), alertas[1]["notas_bajas"])

    def test_umbral_mas_alto(self):
        alertas = ae.buscar_notas_bajas(self.evaluaciones, umbral=3)
        self.assertIn(("exactitud", 3), alertas[1]["notas_bajas"])


class PruebasReporteYCli(BaseConArchivo):
    def test_reporte_incluye_secciones(self):
        datos = ae.leer_evaluaciones(RAIZ / "data" / "evaluaciones_ejemplo.csv")
        reporte = ae.generar_reporte(datos, 2, "data/evaluaciones_ejemplo.csv")
        self.assertIn("## Promedio por dimensión", reporte)
        self.assertIn("EJ-04", reporte)

    def test_linea_de_comandos_genera_archivo(self):
        salida = self.carpeta / "reporte.md"
        codigo = ae.main([str(RAIZ / "data" / "evaluaciones_ejemplo.csv"), "-o", str(salida)])
        self.assertEqual(codigo, 0)
        self.assertTrue(salida.is_file())

    def test_linea_de_comandos_con_error(self):
        codigo = ae.main([str(self.carpeta / "no_existe.csv")])
        self.assertEqual(codigo, 1)


if __name__ == "__main__":
    unittest.main()
