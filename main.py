import sys
from Scanner import Scanner
from error_handler import ErrorHandler
from error_reporter import ErrorReporter

def main():
    code = """// Prueba del analizador léxico con gestión de errores
x = 10 + 5;
\tsi (x >= 10) entonces
\t\tavanzar 100 @;
\t\tgirar derecha;
\tfin_si
mensaje = "Esta cadena nunca se cierra
"""

    print("--- INICIANDO ANÁLISIS LÉXICO ---")

    # 1. Instanciar el manejador de errores
    error_handler = ErrorHandler()

    # 2. Instanciar el Scanner pasando el error_handler
    scanner = Scanner(code, error_handler)

    # 3. Escanear tokens
    tokens = scanner.scan_tokens()

    # 4. Mostrar tokens reconocidos
    print("\n=== TOKENS GENERADOS ===")
    for token in tokens:
        if token.type.name != "NUEVA_LINEA":
            print(token)

    # 5. Imprimir errores y advertencias formateados con contexto de código
    ErrorReporter.print_errors(
        error_handler.errores,
        error_handler.warnings,
        source_code=code,
    )

    # 6. Validar estado final y detener ejecución si ocurrieron errores
    if error_handler.has_errores:
        print("\n[DETENIDO] El proceso de compilación finalizó con errores léxicos.")
        sys.exit(1)

    print("\n[ÉXITO] Análisis léxico completado correctamente.")

if __name__ == "__main__":
    main()