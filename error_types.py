from enum import Enum
from dataclasses import dataclass
from typing import Optional, Dict, Any

class NivelError(Enum):
    WARNING = "WARNING"
    ERROR = "ERROR"
    FATAL = "FATAL"

class FaseError(Enum):
    LEXICO = "LÉXICO"
    SINTACTICO = "SINTÁCTICO"
    SEMANTICO = "SEMÁNTICO"

@dataclass
class ErrorCode:
    codigo: str
    fase: FaseError
    nivel: NivelError
    descripcion: str

@dataclass
class CompilerError:
    error_codigo: ErrorCode
    mensaje: str
    linea: int
    columna: int
    posicion: int = 0
    token: Optional[Any] = None
    contexto: Any = None

    def __str__(self) -> str:
        return (
            f"[{self.error_codigo.codigo}] ({self.error_codigo.fase.value} - "
            f"{self.error_codigo.nivel.value}) Línea {self.linea}, Col {self.columna}: {self.mensaje}"
        )

# Diccionarios de códigos de error (léxicos, sintácticos y semánticos)
ERRORES_LEXICOS: Dict[str, ErrorCode] = {
    "UNKNOWN_CHAR": ErrorCode("L001", FaseError.LEXICO, NivelError.ERROR, "Carácter no reconocido"),
    "UNTERMINATED_STRING": ErrorCode("L002", FaseError.LEXICO, NivelError.ERROR, "Cadena de texto sin cerrar"),
    "INVALID_NUMBER": ErrorCode("L003", FaseError.LEXICO, NivelError.ERROR, "Formato numérico inválido"),
    "INVALID_ESCAPE": ErrorCode("L004", FaseError.LEXICO, NivelError.ERROR, "Secuencia de escape inválida"),
    "LONG_IDENTIFIER": ErrorCode("L005", FaseError.LEXICO, NivelError.WARNING, "Identificador demasiado largo"),
}

ERRORES_SINTACTICOS: Dict[str, ErrorCode] = {
    "UNEXPECTED_TOKEN": ErrorCode("S001", FaseError.SINTACTICO, NivelError.ERROR, "Token inesperado"),
    "MISSING_CLOSING": ErrorCode("S002", FaseError.SINTACTICO, NivelError.ERROR, "Falta palabra clave de cierre"),
    "UNRECOVERABLE_BLOCK": ErrorCode("S003", FaseError.SINTACTICO, NivelError.FATAL, "Error sintáctico fatal"),
}

ERRORES_SEMANTICOS: Dict[str, ErrorCode] = {
    "UNDECLARED_ID": ErrorCode("M001", FaseError.SEMANTICO, NivelError.ERROR, "Identificador no declarado"),
    "TYPE_MISMATCH": ErrorCode("M002", FaseError.SEMANTICO, NivelError.ERROR, "Incompatibilidad de tipos"),
    "UNUSED_VARIABLE": ErrorCode("M003", FaseError.SEMANTICO, NivelError.WARNING, "Variable declarada sin usar"),
}