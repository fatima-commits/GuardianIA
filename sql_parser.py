import sys
import ply.yacc as yacc

from automata import validar_anidamiento
from errores import ErrorSintactico
from ply_comun import LexerDeLista
from sql_lexer import tokens, tokenizar_sql

LENGUAJE = "SQL"

# Precedencia de OR < AND < NOT
precedence = (
    ("left", "OR"),
    ("left", "AND"),
    ("right", "NOT"),
)


def p_programa(p):
    """programa : lista_sentencias
                | lista_sentencias SEMICOLON"""
    p[0] = {"sentencias": p[1]}


def p_lista_sentencias(p):
    """lista_sentencias : sentencia
                        | lista_sentencias SEMICOLON sentencia"""
    p[0] = [p[1]] if len(p) == 2 else p[1] + [p[3]]


def p_sentencia(p):
    """sentencia : consulta_select
                 | update_stmt
                 | delete_stmt
                 | drop_stmt"""
    p[0] = p[1]


def p_consulta_select(p):
    "consulta_select : union_select order_opt limit_opt"
    p[0] = {"tipo": "SELECT", "partes": p[1]}


def p_union_select(p):
    """union_select : select_simple
                    | union_select UNION select_simple"""
    p[0] = [p[1]] if len(p) == 2 else p[1] + [p[3]]


def p_select_simple(p):
    "select_simple : SELECT columnas FROM ID where_opt"
    p[0] = {"columnas": p[2], "tabla": p[4], "condicion": p[5]}


def p_columnas(p):
    """columnas : STAR
                | lista_columnas"""
    p[0] = ["*"] if p[1] == "*" else p[1]


def p_lista_columnas(p):
    """lista_columnas : ID
                      | lista_columnas COMMA ID"""
    p[0] = [p[1]] if len(p) == 2 else p[1] + [p[3]]


def p_update(p):
    "update_stmt : UPDATE ID SET asignaciones where_opt"
    p[0] = {
        "tipo": "UPDATE",
        "tabla": p[2],
        "asignaciones": p[4],
        "condicion": p[5],
    }


def p_asignaciones(p):
    """asignaciones : asignacion
                    | asignaciones COMMA asignacion"""
    p[0] = [p[1]] if len(p) == 2 else p[1] + [p[3]]


def p_asignacion(p):
    "asignacion : ID EQ valor"
    p[0] = (p[1], p[3])


def p_delete(p):
    "delete_stmt : DELETE FROM ID where_opt"
    p[0] = {"tipo": "DELETE", "tabla": p[3], "condicion": p[4]}


def p_drop(p):
    "drop_stmt : DROP TABLE ID"
    p[0] = {"tipo": "DROP", "tabla": p[3]}


def p_where_opt(p):
    """where_opt : WHERE condicion
                 | empty"""
    p[0] = p[2] if len(p) == 3 else None


def p_condicion_binaria(p):
    """condicion : condicion OR condicion
                 | condicion AND condicion"""
    p[0] = {"tipo": p[2].upper(), "izq": p[1], "der": p[3]}


def p_condicion_not(p):
    "condicion : NOT condicion"
    p[0] = {"tipo": "NOT", "valor": p[2]}


def p_condicion_parentesis(p):
    "condicion : LPAREN condicion RPAREN"
    p[0] = p[2]


def p_condicion_comparacion(p):
    "condicion : valor comparador valor"
    p[0] = {"tipo": "COMPARACION", "izq": p[1], "op": p[2], "der": p[3]}


def p_comparador(p):
    """comparador : EQ
                  | NE
                  | LT
                  | GT
                  | LE
                  | GE"""
    p[0] = p[1]


def p_valor(p):
    """valor : ID
             | NUMBER
             | STRING"""
    # Guarda el tipo de token para distinguir columnas (ID) de literales en R2
    p[0] = {"clase": p.slice[1].type, "v": p[1]}


def p_order_opt(p):
    """order_opt : ORDER BY ID direccion_opt
                 | empty"""
    p[0] = (p[3], p[4]) if len(p) == 5 else None


def p_direccion_opt(p):
    """direccion_opt : ASC
                     | DESC
                     | empty"""
    p[0] = p[1].upper() if p[1] else None


def p_limit_opt(p):
    """limit_opt : LIMIT NUMBER
                 | empty"""
    p[0] = p[2] if len(p) == 3 else None


def p_empty(p):
    "empty :"
    p[0] = None


def p_error(tok):
    if tok is None:
        raise ErrorSintactico("la consulta SQL está incompleta", LENGUAJE)
    raise ErrorSintactico(f"error de sintaxis cerca de '{tok.value}'", LENGUAJE)


_parser = yacc.yacc(debug=False, write_tables=False)


def analizar_sql(texto):
    toks = tokenizar_sql(texto)
    if not toks:
        raise ErrorSintactico("la consulta está vacía", LENGUAJE)

    ok, _traza, msg = validar_anidamiento([t.type for t in toks])
    if not ok:
        raise ErrorSintactico(msg, LENGUAJE)

    return _parser.parse(lexer=LexerDeLista(toks))


if __name__ == "__main__":
    if "--debug" in sys.argv:
        yacc.yacc(debug=True, debugfile="sql_parser.out", write_tables=False)
        print("Tabla LALR escrita en sql_parser.out")
    else:
        import pprint
        pprint.pprint(
            analizar_sql(
                "SELECT * FROM pagos WHERE (monto > 1000 AND estado = 'pendiente') OR urgente = 1;"
            )
        )