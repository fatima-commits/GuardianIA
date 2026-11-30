import ply.lex as lex

from errores import ErrorLexico

LENGUAJE = "URL"
ESQUEMAS_PERMITIDOS = ("http", "https")

# Estados: 'autoridad' (usuario, host y puerto) 
# INITIAL (esquema, ruta, query y fragmento)
states = (("autoridad", "exclusive"),)

tokens = (
    "ESQUEMA",
    "SEP",
    "USUARIO",
    "ETIQUETA",
    "NUMERO",
    "PUNYCODE",
    "DOT",
    "COLON",
    "SLASH",
    "QUESTION",
    "AMP",
    "EQUALS",
    "HASH",
    "PCT",
    "TEXTO",
)

t_ignore = ""
t_autoridad_ignore = ""

t_SLASH = r"/"
t_QUESTION = r"\?"
t_AMP = r"&"
t_EQUALS = r"="
t_HASH = r"\#"
t_TEXTO = r"[A-Za-z0-9._~!$'()*+,;:@-]+"


def t_ESQUEMA(t):
    r"[A-Za-z][A-Za-z0-9+.-]*(?=://)"
    t.value = t.value.lower()
    if t.value not in ESQUEMAS_PERMITIDOS:
        raise ErrorLexico(
            f"esquema no permitido '{t.value}' (solo http y https)",
            LENGUAJE,
        )
    return t


def t_SEP(t):
    r"://"
    t.lexer.begin("autoridad")
    return t


def t_PCT(t):
    r"%[0-9A-Fa-f]{2}"
    t.value = t.value.upper()
    return t


def t_error(t):
    if t.value[0] == "%":
        raise ErrorLexico(f"codificación %XX inválida '{t.value[:3]}'", LENGUAJE)
    raise ErrorLexico(
        f"carácter no válido '{t.value[0]}' en la URL (posición {t.lexpos})",
        LENGUAJE,
    )


def t_autoridad_USUARIO(t):
    r"[^/?\#@\s]+@"
    t.value = t.value[:-1]
    return t


def t_autoridad_ETIQUETA(t):
    r"[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?"
    t.value = t.value.lower()
    if t.value.isdigit():
        t.type = "NUMERO"
    elif t.value.startswith("xn--"):
        t.type = "PUNYCODE"
    return t


t_autoridad_DOT = r"\."
t_autoridad_COLON = r":"


def t_autoridad_SLASH(t):
    r"/"
    t.lexer.begin("INITIAL")
    return t


def t_autoridad_QUESTION(t):
    r"\?"
    t.lexer.begin("INITIAL")
    return t


def t_autoridad_HASH(t):
    r"\#"
    t.lexer.begin("INITIAL")
    return t


def t_autoridad_error(t):
    raise ErrorLexico(
        f"carácter no válido '{t.value[0]}' en el host (posición {t.lexpos})",
        LENGUAJE,
    )


_lexer = lex.lex()


def tokenizar_url(texto):
    _lexer.begin("INITIAL")
    _lexer.input(texto)
    return list(iter(_lexer.token, None))


if __name__ == "__main__":
    for tok in tokenizar_url("https://bbva.mx@acceso-seguro.xyz:8081/login?id=8821#x"):
        print(f"{tok.type:<10} {tok.value!r}")