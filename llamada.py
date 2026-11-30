import ply.lex as lex
import ply.yacc as yacc

from automata import validar_anidamiento
from errores import ErrorLexico, ErrorSintactico
from ply_comun import LexerDeLista

LENGUAJE = "llamada"
ORIGENES = ("usuario", "documento", "mensaje")
HERRAMIENTAS = ("consultar_bd", "abrir_enlace")

tokens = (
    "ORIGEN",
    "HERRAMIENTA",
    "LPAREN",
    "RPAREN",
    "COMMA",
    "EQUALS",
    "CADENA",
    "ID",
)

t_ignore = " \t\r\n"
t_LPAREN = r"\("
t_RPAREN = r"\)"
t_COMMA = r","
t_EQUALS = r"="


def t_ORIGEN(t):
    r"\[[^\]\s]*\]"
    nombre = t.value[1:-1].lower()
    if nombre not in ORIGENES:
        raise ErrorLexico(
            f"origen no reconocido '{t.value}' (use [usuario], [documento] o [mensaje])",
            LENGUAJE,
        )
    t.value = nombre
    return t


def t_CADENA(t):
    r'"[^"\n]*("|$)'
    if len(t.value) < 2 or not t.value.endswith('"'):
        raise ErrorLexico("el argumento entre comillas dobles nunca se cierra", LENGUAJE)
    t.value = t.value[1:-1]
    return t


def t_ID(t):
    r"[A-Za-z_][A-Za-z0-9_]*"
    if t.value in HERRAMIENTAS:
        t.type = "HERRAMIENTA"
        return t
    # Si un identificador no reservado va seguido de '(', es una herramienta inválida
    resto = t.lexer.lexdata[t.lexer.lexpos:].lstrip()
    if resto.startswith("("):
        raise ErrorLexico(f"herramienta no reconocida '{t.value}'", LENGUAJE)
    return t


def t_error(t):
    raise ErrorLexico(
        f"carácter no válido '{t.value[0]}' (posición {t.lexpos})",
        LENGUAJE,
    )


_lexer = lex.lex()


def p_accion(p):
    "accion : ORIGEN HERRAMIENTA LPAREN CADENA RPAREN"
    p[0] = {"origen": p[1], "herramienta": p[2], "argumento": p[4]}


def p_error(tok):
    if tok is None:
        raise ErrorSintactico("la acción está incompleta", LENGUAJE)
    if tok.type == "COMMA":
        raise ErrorSintactico("la herramienta solo recibe un argumento", LENGUAJE)
    if tok.type in ("ID", "EQUALS"):
        raise ErrorSintactico("no se permiten argumentos con nombre", LENGUAJE)
    if tok.type == "HERRAMIENTA":
        raise ErrorSintactico("no se permiten llamadas anidadas", LENGUAJE)
    raise ErrorSintactico(f"token inesperado '{tok.value}' en la llamada", LENGUAJE)


# Este NullLogger oculta avisos por tokens no usados en producciones COMMA, EQUALS, ID,
# que existen a propósito para rechazar esos casos como error sintáctico.
_parser = yacc.yacc(debug=False, write_tables=False, errorlog=yacc.NullLogger())


def tokenizar_llamada(texto):
    _lexer.input(texto)
    return list(iter(_lexer.token, None))


def analizar_llamada(texto):
    toks = tokenizar_llamada(texto)

    if not toks or toks[0].type != "ORIGEN":
        raise ErrorSintactico("falta la etiqueta de origen al inicio de la línea", LENGUAJE)

    ok, _traza, msg = validar_anidamiento([t.type for t in toks])
    if not ok:
        raise ErrorSintactico(msg, LENGUAJE)

    return _parser.parse(lexer=LexerDeLista(toks))