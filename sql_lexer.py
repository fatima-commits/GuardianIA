import ply.lex as lex

from errores import ErrorLexico

LENGUAJE = "SQL"

reserved = {
    "select": "SELECT",
    "from": "FROM",
    "where": "WHERE",
    "update": "UPDATE",
    "set": "SET",
    "delete": "DELETE",
    "drop": "DROP",
    "table": "TABLE",
    "union": "UNION",
    "order": "ORDER",
    "by": "BY",
    "asc": "ASC",
    "desc": "DESC",
    "limit": "LIMIT",
    "and": "AND",
    "or": "OR",
    "not": "NOT",
}

tokens = [
    "ID",
    "NUMBER",
    "STRING",
    "EQ",
    "NE",
    "LT",
    "GT",
    "LE",
    "GE",
    "STAR",
    "COMMA",
    "LPAREN",
    "RPAREN",
    "SEMICOLON",
] + list(reserved.values())

t_LE = r"<="
t_GE = r">="
t_NE = r"<>"
t_EQ = r"="
t_LT = r"<"
t_GT = r">"

t_STAR = r"\*"
t_COMMA = r","
t_LPAREN = r"\("
t_RPAREN = r"\)"
t_SEMICOLON = r";"

t_ignore = " \t\r\n"


def t_STRING(t):
    r"'[^'\n]*('|$)"
    if len(t.value) < 2 or not t.value.endswith("'"):
        raise ErrorLexico(
            f"la cadena {t.value.rstrip(';')} nunca se cierra",
            LENGUAJE,
        )
    t.value = t.value[1:-1]
    return t


def t_NUMBER(t):
    r"\d+(\.\d+)?"
    t.value = float(t.value) if "." in t.value else int(t.value)
    return t


def t_ID(t):
    r"[a-zA-Z_][a-zA-Z0-9_]*"
    # Reclasifica palabras reservadas sin distinguir mayúsculas/minúsculas
    t.type = reserved.get(t.value.lower(), "ID")
    if t.type == "ID":
        t.value = t.value.lower()
    return t


def t_error(t):
    raise ErrorLexico(
        f"'{t.value[0]}' no es un símbolo del lenguaje (posición {t.lexpos})",
        LENGUAJE,
    )


_lexer = lex.lex()


def tokenizar_sql(texto):
    _lexer.input(texto)
    return list(iter(_lexer.token, None))


if __name__ == "__main__":
    for tok in tokenizar_sql("SELECT nombre FROM empleos WHERE ciudad = 'GDL';"):
        print(f"{tok.type:<10} {tok.value!r}")