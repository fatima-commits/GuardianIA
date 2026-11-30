class ErrorGuardian(Exception):
    categoria = "Error"

    def __init__(self, mensaje, lenguaje=None):
        super().__init__(mensaje)
        self.mensaje = mensaje
        self.lenguaje = lenguaje

    def __str__(self):
        donde = f" ({self.lenguaje})" if self.lenguaje else ""
        return f"{self.categoria}{donde}: {self.mensaje}"


class ErrorLexico(ErrorGuardian):
    categoria = "Error léxico"


class ErrorSintactico(ErrorGuardian):
    categoria = "Error sintáctico"


class ErrorSemantico(ErrorGuardian):
    categoria = "Error semántico"