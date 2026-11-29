from Scanner import Scanner
from TokenTypes import TokenType


def main():
    code = '''
    avanzar 100
    si x >= 10 y !falso entonces
        mientras x != 0
            x = x - 1
        fin_mientras
    sino
        para i
            girar 90
        fin_para
    fin_si
    repetir
        avanzar 5 % 2
    fin_repetir
    funcion f(a, b): { [1] ; . }
    '''

    print("=== Análisis Léxico ===")
    scanner = Scanner(code)
    tokens = scanner.scan_tokens()

    print("\n=== TOKENS GENERADOS ===")
    for t in tokens:
        print(t)

    print("\n=== VALIDADORES ===")
    for t in tokens:
        etiquetas = []
        if t.is_arithmetic_operator(): etiquetas.append("aritmético")
        if t.is_comparison_operator(): etiquetas.append("comparación")
        if t.is_logical_operator(): etiquetas.append("lógico")
        if t.is_delimiter(): etiquetas.append("delimitador")
        if t.is_grouping(): etiquetas.append("agrupador")
        if t.is_closing_keyword(): etiquetas.append("cierre")
        if etiquetas:
            print(f"{t.value!r:>15} -> {', '.join(etiquetas)}")

    print("\n=== CIERRES REGISTRADOS EN KEYWORDS ===")
    for kw in ('fin_si', 'fin_mientras', 'fin_para', 'fin_repetir'):
        print(f"{kw:<13} -> {scanner.keywords[kw].name}")


if __name__ == "__main__":
    main()
