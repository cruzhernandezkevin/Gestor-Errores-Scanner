from typing import List, Dict, Any, Optional
from TokenTypes import TokenType
from Token import Token
from error_handler import ErrorHandler

class Scanner:
    PALABRAS_RESERVADAS = {
        "si": TokenType.SI,
        "entonces": TokenType.ENTONCES,
        "sino": TokenType.SINO,
        "fin_si": TokenType.FIN_SI,
        "mientras": TokenType.MIENTRAS,
        "fin_mientras": TokenType.FIN_MIENTRAS,
        "para": TokenType.PARA,
        "fin_para": TokenType.FIN_PARA,
        "repetir": TokenType.REPETIR,
        "fin_repetir": TokenType.FIN_REPETIR,
        "funcion": TokenType.FUNCION,
        "y": TokenType.AND,
        "o": TokenType.OR,
        "verdadero": TokenType.BOOLEANO,
        "falso": TokenType.BOOLEANO,
        "avanzar": TokenType.SENTENCIA,
        "retroceder": TokenType.SENTENCIA,
        "girar": TokenType.SENTENCIA,
        "color": TokenType.SENTENCIA,
        "izquierda": TokenType.DIRECCION,
        "derecha": TokenType.DIRECCION,
        "rojo": TokenType.COLOR,
        "azul": TokenType.COLOR,
        "verde": TokenType.COLOR,
        "negro": TokenType.COLOR,
    }

    def __init__(self, fuente: str, error_handler: Optional[ErrorHandler] = None):
        self.fuente = fuente
        self.tokens: List[Token] = []
        self.inicio = 0
        self.actual = 0
        self.linea = 1
        self.columna = 1
        self.posicion = 0
        self.col_inicio = 1

        # Inyección del manejador de errores
        self.error_handler = error_handler if error_handler is not None else ErrorHandler()

    def is_at_end(self) -> bool:
        return self.actual >= len(self.fuente)

    def advance(self) -> str:
        ch = self.fuente[self.actual]
        self.actual += 1
        self.columna += 1
        return ch

    def peek(self) -> str:
        if self.is_at_end():
            return "\0"
        return self.fuente[self.actual]

    def match(self, expected: str) -> bool:
        if self.is_at_end() or self.fuente[self.actual] != expected:
            return False
        self.actual += 1
        self.columna += 1
        return True

    def add_token(self, token_type: TokenType, value: Any = None):
        texto = self.fuente[self.inicio:self.actual]
        if value is None:
            value = texto
        self.tokens.append(
            Token(
                type=token_type,
                value=value,
                linea=self.linea,
                columna=self.col_inicio,
                posicion=self.inicio,
            )
        )

    def scan_tokens(self) -> List[Token]:
        while not self.is_at_end():
            self.inicio = self.actual
            self.col_inicio = self.columna
            self.scan_token()

        self.tokens.append(
            Token(TokenType.EOF, "", self.linea, self.columna, self.actual)
        )
        return self.tokens

    def scan_token(self):
        c = self.advance()

        if c == "(":
            self.add_token(TokenType.PAREN_IZQ)
        elif c == ")":
            self.add_token(TokenType.PAREN_DER)
        elif c == "{":
            self.add_token(TokenType.LLAVE_IZQ)
        elif c == "}":
            self.add_token(TokenType.LLAVE_DER)
        elif c == "[":
            self.add_token(TokenType.CORCHETE_IZQ)
        elif c == "]":
            self.add_token(TokenType.CORCHETE_DER)
        elif c == ",":
            self.add_token(TokenType.COMA)
        elif c == ".":
            self.add_token(TokenType.PUNTO)
        elif c == ";":
            self.add_token(TokenType.PUNTO_COMA)
        elif c == ":":
            self.add_token(TokenType.DOS_PUNTOS)
        elif c == "=":
            self.add_token(TokenType.IGUAL if self.match("=") else TokenType.ASIGNACION)
        elif c == "!":
            self.add_token(TokenType.DIFERENTE if self.match("=") else TokenType.NOT)
        elif c == "<":
            self.add_token(TokenType.MENOR_IGUAL if self.match("=") else TokenType.MENOR)
        elif c == ">":
            self.add_token(TokenType.MAYOR_IGUAL if self.match("=") else TokenType.MAYOR)
        elif c == "+":
            self.add_token(TokenType.SUMA)
        elif c == "-":
            self.add_token(TokenType.RESTA)
        elif c == "*":
            self.add_token(TokenType.MULTIPLICACION)
        elif c == "/":
            if self.match("/"):
                while self.peek() != "\n" and not self.is_at_end():
                    self.advance()
            else:
                self.add_token(TokenType.DIVISION)
        elif c == "%":
            self.add_token(TokenType.MODULO)
        elif c in (" ", "\t", "\r"):
            pass
        elif c == "\n":
            self.add_token(TokenType.NUEVA_LINEA, "\\n")
            self.linea += 1
            self.columna = 1
        elif c == '"':
            self.string()
        elif c.isdigit():
            self.number()
        elif c.isalpha() or c == "_":
            self.identifier()
        else:
            # En lugar de lanzar una excepción, se reporta al error_handler
            col_error = max(1, self.columna - 1)
            self.error_handler.report_unknown_char(c, self.linea, col_error, self.inicio)

    def string(self):
        linea_inicio = self.linea
        col_inicio = max(1, self.columna - 1)
        pos_inicio = self.inicio

        while self.peek() != '"' and not self.is_at_end():
            if self.peek() == "\n":
                self.linea += 1
                self.columna = 1
            self.advance()

        if self.is_at_end():
            self.error_handler.report_unterminated_string(
                linea=linea_inicio,
                columna=col_inicio,
                posicion=pos_inicio,
            )
            return

        self.advance()
        value = self.fuente[self.inicio + 1 : self.actual - 1]
        self.add_token(TokenType.CADENA, value)

    def number(self):
        es_decimal = False
        while self.peek().isdigit():
            self.advance()

        if self.peek() == "." and self.actual + 1 < len(self.fuente) and self.fuente[self.actual + 1].isdigit():
            es_decimal = True
            self.advance()
            while self.peek().isdigit():
                self.advance()

        texto = self.fuente[self.inicio:self.actual]
        valor = float(texto) if es_decimal else int(texto)
        self.add_token(TokenType.NUMERO, valor)

    def identifier(self):
        while self.peek().isalnum() or self.peek() == "_":
            self.advance()

        texto = self.fuente[self.inicio:self.actual]
        tipo = self.PALABRAS_RESERVADAS.get(texto, TokenType.ID)

        if tipo == TokenType.BOOLEANO:
            self.add_token(tipo, texto == "verdadero")
        else:
            self.add_token(tipo, texto)