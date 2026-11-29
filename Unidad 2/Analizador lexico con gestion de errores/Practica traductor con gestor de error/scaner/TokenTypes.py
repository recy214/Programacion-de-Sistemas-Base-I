from enum import Enum, auto

class TokenType(Enum):
    #Instrucciones de turtle
    SENTENCIA = auto()

    #tipos de datos primitivos
    NUMERO = auto()
    CADENA = auto()
    BOOLEANO = auto()

    #delimitadores
    COMA =auto()
    DOSPUNTOS = auto()
    PUNTO = auto()
    PUNTO_COMA = auto()

    #operadores aritmeticos
    SUMA = auto()
    RESTA = auto()
    MULTIPLICACION = auto()
    DIVISION = auto()
    MODULO = auto()
    ASIGNACION = auto()

    #operaciones de comparacion
    IGUAL = auto()
    DIFERENTE = auto()
    MENOR = auto()
    MAYOR = auto()
    MENOR_IGUAL = auto()
    MAYOR_IGUAL = auto()

    #operadores logicos
    AND = auto()
    OR = auto()
    NOT = auto()

    #estructuras de control
    SI = auto()
    ENTONCES = auto()
    SINO = auto()
    FIN_SI = auto()
    MIENTRAS = auto()
    FIN_MIENTRAS =auto()
    PARA = auto()
    FIN_PARA = auto()
    REPETIR = auto()
    FIN_REPETIR = auto()

    #simbolo de agrupacion
    LLAVE_IZQ = auto()
    LLAVE_DER = auto()
    CORCHETE_IZQ =auto()
    CORCHETE_DER = auto()
    PAREN_IZQ = auto()
    PAREN_DER = auto()

    #identificadores y funciones
    ID = auto()
    FUNCION = auto()

    #literales especiales
    COLOR = auto()
    DIRECCION = auto()

    #especiales
    COMENTARIO = auto()
    NUEVA_LINEA = auto()
    INDENT = auto()
    DEDENT = auto()
    EOF = auto()

    #tokens adicionales
    PREGUNTA = auto()
    AMPERSAND = auto()
    