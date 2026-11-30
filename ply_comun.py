class LexerDeLista:
    """Adaptador para entregar a PLY yacc una lista de tokens ya generada."""

    def __init__(self, tokens):
        self._tokens = list(tokens)
        self._i = 0

    def token(self):
        if self._i < len(self._tokens):
            tok = self._tokens[self._i]
            self._i += 1
            return tok
        return None