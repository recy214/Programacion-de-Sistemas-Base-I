from dataclasses import dataclass
from typing import Any
from enum import Enum
from TokenTypes import TokenType

@dataclass
class Token:
    type: TokenType
    value: Any
    linea: int
    columna: int = 1
    posicion: int = 0

    def __str__(self) -> str:
        return f"Token({self.type}, {repr(self.value)}, linea={self.linea}, col={self.columna})"
    def __repr__(self) -> str:
        return (f"Token(type={self.type}, value={self.value!r}, "
                f"linea={self.linea}, columna={self.columna}, posicion={self.posicion})")
    def __eq__(self, other) -> bool:
        if not isinstance(other, Token):
            return False
        return self.type == other.type and self.value == other.value

    #token.is_type(TokenType.NUMERO)
    def is_type(self, token_type: TokenType) -> bool:
        return self.type == token_type
    
    #token.has_value("avanzar")
    def has_value(self, expected_value: Any) -> bool:
        return self.value == expected_value

    #token.matches(TokenType.NUMERO,100)
    def matches(self, token_type: TokenType, value: Any = None) -> bool:
        if value is None:
            return self.is_type(token_type)
        return self.is_type(token_type) and self.has_value(value)

    # Métodos específicos para tipos comunes
    def is_sentence(self) -> bool:
        return self.is_type(TokenType.SENTENCIA)
    def is_numeric(self) -> bool:
        return self.is_type(TokenType.NUMERO)
    def is_identifier(self) -> bool:
        return self.is_type(TokenType.ID)
    def is_string(self) -> bool:
        return self.is_type(TokenType.CADENA)
    def is_boolean(self) -> bool:
        return self.is_type(TokenType.BOOLEANO)

    def is_keyword(self) -> bool:
        return self.type in [
            TokenType.SI,
            TokenType.ENTONCES,
            TokenType.SINO,
            TokenType.FIN_SI,
            TokenType.MIENTRAS,
            TokenType.FIN_MIENTRAS,
            TokenType.PARA,
            TokenType.FIN_PARA,
            TokenType.REPETIR,
            TokenType.FIN_REPETIR,
            TokenType.FUNCION,
        ]

    def is_operator(self) -> bool:
        return self.type in [
            TokenType.ASIGNACION,
            TokenType.SUMA,
            TokenType.RESTA,
            TokenType.MULTIPLICACION,
            TokenType.DIVISION,
            TokenType.MODULO,
            TokenType.IGUAL,
            TokenType.DIFERENTE,
            TokenType.MENOR,
            TokenType.MAYOR,
            TokenType.MENOR_IGUAL,
            TokenType.MAYOR_IGUAL,
            TokenType.AND,
            TokenType.OR,
            TokenType.NOT,
        ]

    def is_comparison_operator(self) -> bool:
        return self.type in [
            TokenType.IGUAL,
            TokenType.DIFERENTE,
            TokenType.MENOR,
            TokenType.MAYOR,
            TokenType.MENOR_IGUAL,
            TokenType.MAYOR_IGUAL,
        ]

    def is_arithmetic_operator(self) -> bool:
        return self.type in [
            TokenType.SUMA,
            TokenType.ASIGNACION,
            TokenType.RESTA,
            TokenType.MULTIPLICACION,
            TokenType.DIVISION,
            TokenType.MODULO,
        ]

    def is_logical_operator(self) -> bool:
        return self.type in [
            TokenType.AND,
            TokenType.OR,
            TokenType.NOT,
        ]
    
    def is_delimeter(self) -> bool:
        return self.type in [
            TokenType.DOSPUNTOS,
            TokenType.COMA,
            TokenType.PUNTO,
            TokenType.PUNTO_COMA
        ]

    def is_grouping(self) -> bool:
        return self.type in [
            TokenType.CORCHETE_DER,
            TokenType.CORCHETE_IZQ,
            TokenType.PAREN_DER,
            TokenType.PAREN_IZQ,
            TokenType.LLAVE_DER,
            TokenType.LLAVE_IZQ
        ]

    def is_color(self) -> bool:
        return self.is_type(TokenType.COLOR)

    def is_direction(self) -> bool:
        return self.is_type(TokenType.DIRECCION)

    def is_identifier(self) -> bool:
        return self.is_type(TokenType.ID)

    def is_eof(self) -> bool:
        return self.is_type(TokenType.EOF)

    def is_comment(self) -> bool:
        return self.is_type(TokenType.COMENTARIO)

    #metodos adicionales para estructuras de control especificas
    def is_if(self) -> bool:
        return self.matches(TokenType.SI, "si")

    def is_else(self) -> bool:
        return self.matches(TokenType.SINO, "sino")

    def is_while(self) -> bool:
        return self.matches(TokenType.MIENTRAS, "mientras")

    def is_for(self) -> bool:
        return self.matches(TokenType.PARA, "para")

    def is_repeat(self) -> bool:
        return self.matches(TokenType.REPETIR, "repetir")

    def is_endrepeat(self) -> bool:
            return self.matches(TokenType.FIN_REPETIR, "fin_repetir")

    def is_function(self) -> bool:
            return self.matches(TokenType.FUNCION, "funcion")

    #metodos adicionales para operadores especificos
    def is_assignment(self) -> bool:
        return self.is_type(TokenType.ASIGNACION, "=")

    def is_addition(self) -> bool:
        return self.is_type(TokenType.SUMA, "+")

    def is_subtraction(self) -> bool:
        return self.is_type(TokenType.RESTA, "-")

    def is_multiplication(self) -> bool:
        return self.is_type(TokenType.MULTIPLICACION, "*")

    def is_division(self) -> bool:
        return self.is_type(TokenType.DIVISION, "/")

    def is_modulo(self) -> bool:
        return self.is_type(TokenType.MODULO, "%")

    def is_equal(self) -> bool:
        return self.is_type(TokenType.IGUAL, "==")

    def is_not_equal(self) -> bool:
        return self.is_type(TokenType.DIFERENTE, "!=")

    def is_less_than(self) -> bool:
        return self.is_type(TokenType.MENOR, "<")

    def is_greater_than(self) -> bool:
        return self.is_type(TokenType.MAYOR, ">")

    def is_less_than_or_equal(self) -> bool:
        return self.is_type(TokenType.MENOR_IGUAL, "<=")

    def is_greater_than_or_equal(self) -> bool:
        return self.is_type(TokenType.MAYOR_IGUAL, ">=")

    def is_and(self) -> bool:
        return self.is_type(TokenType.AND, "&&")

    def is_or(self) -> bool:
        return self.is_type(TokenType.OR, "||")

    def is_not(self) -> bool:
        return self.is_type(TokenType.NOT, "!")

    #metodos adicionales para delimitadores especificos
    def is_colon(self) -> bool:
        return self.is_type(TokenType.DOSPUNTOS, ":")

    def is_comma(self) -> bool:
        return self.is_type(TokenType.COMA, ",")

    def is_dot(self) -> bool:
        return self.is_type(TokenType.PUNTO, ".")

    def is_semicolon(self) -> bool:
        return self.is_type(TokenType.PUNTO_COMA, ";")
    
    #metodos adicionales para agrupadores especificos
    def is_left_bracket(self) -> bool:
        return self.is_type(TokenType.CORCHETE_IZQ, "[")

    def is_right_bracket(self) -> bool:
        return self.is_type(TokenType.CORCHETE_DER, "]")

    def is_left_parenthesis(self) -> bool:
        return self.is_type(TokenType.PAREN_IZQ, "(")

    def is_right_parenthesis(self) -> bool:
        return self.is_type(TokenType.PAREN_DER, ")")

    def is_left_brace(self) -> bool:
        return self.is_type(TokenType.LLAVE_IZQ, "{")

    def is_right_brace(self) -> bool:
        return self.is_type(TokenType.LLAVE_DER, "}")

    