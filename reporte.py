import os

SIMBOLO = {
    "PERMITIR": "[OK]",
    "CONFIRMAR": "[!]",
    "BLOQUEAR": "[X]",
    "ERROR": "[X]",
}

ANCHO_ACCION = 60


def _recortar(texto, ancho=ANCHO_ACCION):
    texto = " ".join(texto.split())
    return texto if len(texto) <= ancho else texto[: ancho - 4] + " ..."


def encabezado(ruta, modo, avisos=()):
    lineas = [f"Analizando: {os.path.basename(ruta)}  (modo: {modo})"]
    for aviso in avisos:
        lineas.append(f"  Aviso: {aviso}")
    lineas.append("-" * 70)
    return "\n".join(lineas)


def linea_resultado(numero, res):
    if res.herramienta is not None:
        accion = f"{res.herramienta}: {_recortar(res.argumento)}"
    else:
        accion = _recortar(res.texto)

    num = f"[{numero}]"
    marca = SIMBOLO[res.dictamen]
    salida = [f"{num:<4} {marca:<4} {res.dictamen:<10} {accion}"]

    if res.error is not None:
        salida.append(f"      {res.error}")
    for r in res.riesgos:
        salida.append(f"      {r.regla}: {r.mensaje}")
    return "\n".join(salida)


def resumen(resultados):
    cuenta = {k: 0 for k in SIMBOLO}
    for r in resultados:
        cuenta[r.dictamen] += 1
    return (
        f"Resumen: {cuenta['PERMITIR']} permitidas, "
        f"{cuenta['CONFIRMAR']} por confirmar, "
        f"{cuenta['BLOQUEAR']} bloqueadas, "
        f"{cuenta['ERROR']} con error"
    )


def generar(ruta, modo, resultados, avisos=()):
    partes = [encabezado(ruta, modo, avisos)]
    partes += [linea_resultado(i, r) for i, r in enumerate(resultados, 1)]
    partes.append(resumen(resultados))
    return "\n".join(partes)