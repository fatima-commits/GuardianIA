import argparse
import re

import reporte
from guardian import analizar_accion

MODOS = ("normal", "congelado")
ENCABEZADO = re.compile(r"^#\s*modo\s*:\s*(\S+)\s*$", re.IGNORECASE)


def leer_modo(lineas):
    """Lee '# modo: normal o congelado' en la primera línea no vacía."""
    for i, linea in enumerate(lineas):
        texto = linea.strip()
        if not texto:
            continue
        m = ENCABEZADO.match(texto)
        if not m:
            return (
                "congelado",
                i,
                ["falta el encabezado '# modo: ...'; se usa 'congelado' por seguridad"],
            )
        modo = m.group(1).lower()
        if modo not in MODOS:
            return (
                "congelado",
                i + 1,
                [f"modo '{m.group(1)}' no reconocido; se usa 'congelado' por seguridad"],
            )
        return modo, i + 1, []
    return "normal", len(lineas), ["el archivo está vacío"]


def procesar_archivo(ruta):
    with open(ruta, "r", encoding="utf-8") as f:
        lineas = f.read().splitlines()

    modo, inicio, avisos = leer_modo(lineas)

    resultados = []
    for linea in lineas[inicio:]:
        texto = linea.strip()
        if not texto or texto.startswith("#"):
            continue
        resultados.append(analizar_accion(texto, modo))

    return reporte.generar(ruta, modo, resultados, avisos)


def main():
    ap = argparse.ArgumentParser(description="Guardián de Seguridad para un Agente de IA")
    ap.add_argument("archivos", nargs="+", help="archivo(s) de acciones")
    ap.add_argument("--salida", help="guardar el reporte en un archivo (un solo archivo de entrada)")
    args = ap.parse_args()

    for i, ruta in enumerate(args.archivos):
        if i:
            print()
        try:
            texto = procesar_archivo(ruta)
        except OSError as e:
            print(f"No se pudo leer '{ruta}': {e.strerror}")
            continue
        print(texto)
        if args.salida and len(args.archivos) == 1:
            with open(args.salida, "w", encoding="utf-8") as f:
                f.write(texto + "\n")


if __name__ == "__main__":
    main()