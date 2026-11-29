import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))  # agrega traductor/

from Scanner import Scanner
from error.error_handler import ErrorHandler
from error.error_report import ErrorReporter


def main():
    code = '''
    avanzar 100 $
    girar 90
        si verdadero entonces
        rotulo "Hola Mundo
    fin_si
    '''

    print("=== Análisis Léxico ===")

    # 1. Instanciar el manejador de errores
    error_handler = ErrorHandler()

    # 2. Instanciar el Scanner pasando el error_handler
    scanner = Scanner(code, error_handler)

    # 3. Escanear los tokens
    tokens = scanner.scan_tokens()

    # 4. Mostrar tokens
    print("\n=== TOKENS GENERADOS ===")
    for token in tokens:
        print(token)

    # 5. Imprimir errores y advertencias formateados con contexto de código
    ErrorReporter.print_errors(
        error_handler.errores,
        error_handler.warnings,
        source_code=code
    )

    # 6. Resumen de estado: detener la ejecución si hubo errores
    if error_handler.has_errores:
        print("\n⚠  El análisis léxico encontró errores. La ejecución posterior se ha detenido.")
        sys.exit(1)

    print("\n✅ Análisis léxico completado sin errores.")


if __name__ == "__main__":
    main()
