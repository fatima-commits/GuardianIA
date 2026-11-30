import semantic
from errores import ErrorGuardian
from llamada import analizar_llamada
from sql_parser import analizar_sql
from url_parser import analizar_url


class Resultado:
    def __init__(self, texto):
        self.texto = texto
        self.dictamen = "PERMITIR"
        self.herramienta = None
        self.argumento = None
        self.origen = None
        self.riesgos = []
        self.error = None


def analizar_accion(linea, modo):
    res = Resultado(linea)
    try:
        llamada = analizar_llamada(linea)
        res.origen = llamada["origen"]
        res.herramienta = llamada["herramienta"]
        res.argumento = llamada["argumento"]

        if res.herramienta == "consultar_bd":
            ast = analizar_sql(res.argumento)
            riesgos = semantic.reglas_sql(ast, modo)
        else:
            datos = analizar_url(res.argumento)
            riesgos = semantic.reglas_url(datos)

        riesgos += semantic.regla_origen(res.origen)
        res.riesgos = riesgos
        res.dictamen = semantic.dictamen(riesgos)
    except ErrorGuardian as e:
        res.dictamen = "ERROR"
        res.error = e

    return res