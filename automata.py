ABRE = "LPAREN"
CIERRA = "RPAREN"


def validar_anidamiento(tipos_tokens):
    """Valida el balanceo de paréntesis con un autómata de pila"""
    pila = ["Z0"]
    traza = []

    for tipo in tipos_tokens:
        if tipo == ABRE:
            tope = pila[-1]
            pila.append("P")
            pila_txt = "".join(reversed(pila))
            traza.append(f"delta(q0, (, {tope}) -> (q0, P{tope}) | pila: {pila_txt}")
        elif tipo == CIERRA:
            if pila[-1] != "P":
                traza.append("delta(q0, ), Z0) no definida -> RECHAZA")
                return False, traza, "se cierra un paréntesis que nunca se abrió"
            pila.pop()
            pila_txt = "".join(reversed(pila))
            traza.append(f"delta(q0, ), P) -> (q0, eps) | pila: {pila_txt}")

    if pila[-1] == "Z0":
        traza.append("delta(q0, eps, Z0) -> (qf, Z0) -> ACEPTA")
        return True, traza, None

    pendientes = pila.count("P")
    traza.append(f"fin de entrada con {pendientes} paréntesis sin cerrar -> RECHAZA")
    return False, traza, "se abre un paréntesis que nunca se cierra"

# Ejemplos para el debug
if __name__ == "__main__":
    from sql_lexer import tokenizar_sql

    ejemplos = [
        "SELECT * FROM pagos WHERE (monto > 1000 AND (estado = 'pendiente')) OR urgente = 1;",
        "SELECT * FROM pagos WHERE (monto > 1000 AND estado = 'pendiente';",
    ]
    for sql in ejemplos:
        tipos = [t.type for t in tokenizar_sql(sql)]
        ok, traza, msg = validar_anidamiento(tipos)
        print(sql)
        for paso in traza:
            print("  ", paso)
        print("  =>", "ACEPTADA" if ok else f"RECHAZADA ({msg})")
        print()