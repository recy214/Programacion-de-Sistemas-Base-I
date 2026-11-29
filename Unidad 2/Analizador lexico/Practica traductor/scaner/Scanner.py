from TokenTypes import TokenType
from Token import Token
from typing import List, Dict, Any


class Scanner:
    def __init__(self, fuente: str):
        self.fuente = fuente
        self.tokens: List[Token] = []
        self.inicio = 0
        self.actual = 0
        self.linea = 1
        self.columna = 1
        self.posicion = 0

        # Palabras clave y sus correspondientes tipos de token
        # (incluye todas las de cierre: fin_si, fin_mientras, fin_para, fin_repetir)
        self.keywords: Dict[str, TokenType] = {
            'si': TokenType.SI,
            'sino': TokenType.SINO,
            'entonces': TokenType.ENTONCES,
            'fin_si': TokenType.FIN_SI,
            'mientras': TokenType.MIENTRAS,
            'fin_mientras': TokenType.FIN_MIENTRAS,
            'para': TokenType.PARA,
            'fin_para': TokenType.FIN_PARA,
            'repetir': TokenType.REPETIR,
            'fin_repetir': TokenType.FIN_REPETIR,
            'funcion': TokenType.FUNCION,
            'verdadero': TokenType.BOOLEANO,
            'falso': TokenType.BOOLEANO,
            'y': TokenType.AND,
            'o': TokenType.OR,
        }

        # Instrucciones específicas de turtle
        self.turtle_instructions = {
            'avanzar', 'retroceder', 'derecha', 'izquierda', 'posicionar', 'poner_x', 'poner_y', 'circulo', 'velocidad',
            'bajar_lapiz', 'levantar_lapiz', 'grosor_lapiz', 'color_lapiz', 'rellenar_color', 'comenzar_relleno',
            'terminar_relleno', 'reiniciar', 'limpiar', 'escribir', 'mostrar_tortuga', 'ocultar_tortuga', 'forma',
            'posicion', 'coord_x', 'coord_y', 'direccion', 'distancia', 'grados', 'radianes', 'esta_bajado', 'color',
            'es_visible', 'girar', 'grosor'
        }

        # Colores predefinidos
        self.colors = {
            'rojo', 'azul', 'verde', 'amarillo', 'negro', 'blanco', 'naranja', 'morado', 'rosa', 'gris', 'marron', 'cyan'
        }

        # Direcciones predefinidas
        self.directions = {'norte', 'sur', 'este', 'oeste'}

    # Escanea todo el código fuente y devuelve una lista de tokens
    def scan_tokens(self) -> List[Token]:
        while not self.is_at_end():
            self.inicio = self.actual
            self.scan_token()

        # Añadir token de fin de archivo
        self.add_token(TokenType.EOF, "")
        return self.tokens

    # Procesa el siguiente símbolo
    def scan_token(self):
        c = self.advance()

        # Tokens de un solo caracter
        if c == '(':
            self.add_token(TokenType.PAREN_IZQ)
        elif c == ')':
            self.add_token(TokenType.PAREN_DER)
        elif c == '{':
            self.add_token(TokenType.LLAVE_IZQ)
        elif c == '}':
            self.add_token(TokenType.LLAVE_DER)
        elif c == '[':
            self.add_token(TokenType.CORCHETE_IZQ)
        elif c == ']':
            self.add_token(TokenType.CORCHETE_DER)
        elif c == ',':
            self.add_token(TokenType.COMA)
        elif c == '.':
            self.add_token(TokenType.PUNTO)
        elif c == ';':
            self.add_token(TokenType.PUNTO_COMA)
        elif c == ':':
            self.add_token(TokenType.DOSPUNTOS)
        elif c == '?':
            self.add_token(TokenType.PREGUNTA)
        elif c == '&':
            self.add_token(TokenType.AMPERSAND)

        # Operadores de uno o dos caracteres
        elif c == '=':
            self.add_token(TokenType.IGUAL if self.match('=') else TokenType.ASIGNACION)
        elif c == '!':
            self.add_token(TokenType.DIFERENTE if self.match('=') else TokenType.NOT)
        elif c == '<':
            self.add_token(TokenType.MENOR_IGUAL if self.match('=') else TokenType.MENOR)
        elif c == '>':
            self.add_token(TokenType.MAYOR_IGUAL if self.match('=') else TokenType.MAYOR)
        elif c == '+':
            self.add_token(TokenType.SUMA)
        elif c == '-':
            self.add_token(TokenType.RESTA)
        elif c == '*':
            self.add_token(TokenType.MULTIPLICACION)
        elif c == '/':
            if self.match('/'):
                while self.peek() != '\n' and not self.is_at_end():
                    self.advance()
            else:
                self.add_token(TokenType.DIVISION)
        elif c == '%':
            self.add_token(TokenType.MODULO)

        # Espacios en blanco
        elif c in ' \t\r':
            pass  # Ignorar espacios en blanco

        # Nueva línea
        elif c == '\n':
            self.add_token(TokenType.NUEVA_LINEA)
            self.linea += 1
            self.columna = 0

        # Cadenas de texto
        elif c == '"':
            self.string()

        # Números
        elif c.isdigit():
            self.number()

        # Identificadores y palabras clave
        elif c.isalpha() or c == '_':
            self.identifier()

        else:
            raise Exception(f"Carácter no reconocido: '{c}' (Línea {self.linea}, Columna {max(1, self.columna - 1)})")

    def number(self):
        while self.peek().isdigit():
            self.advance()
        if self.peek() == '.' and self.peek_next().isdigit():
            self.advance()
            while self.peek().isdigit():
                self.advance()
        text = self.fuente[self.inicio:self.actual]
        value = float(text) if '.' in text else int(text)
        self.add_token(TokenType.NUMERO, value)

    def string(self):
        linea_inicio = self.linea
        col_inicio = max(1, self.columna - 1)
        while self.peek() != '"' and not self.is_at_end():
            if self.peek() == '\n':
                self.linea += 1
                self.columna = 1
            self.advance()

        if self.is_at_end():
            raise Exception(f"Cadena de texto sin cerrar (Línea {linea_inicio}, Columna {col_inicio})")
        self.advance()
        value = self.fuente[self.inicio + 1:self.actual - 1]
        self.add_token(TokenType.CADENA, value)

    # Mira el siguiente carácter sin consumirlo
    def peek(self) -> str:
        if self.is_at_end():
            return '\0'
        return self.fuente[self.actual]

    # Mira el carácter después del siguiente sin consumirlo
    def peek_next(self) -> str:
        if self.actual + 1 >= len(self.fuente):
            return '\0'
        return self.fuente[self.actual + 1]

    # Añade un nuevo token a la lista
    def add_token(self, token_type: TokenType, value: Any = None):
        if value is None:
            value = self.fuente[self.inicio:self.actual]

        # Calcular la columna exacta de inicio del lexema
        columna = self.columna - (self.actual - self.inicio)

        self.tokens.append(Token(
            type=token_type,
            value=value,
            linea=self.linea,
            columna=columna,
            posicion=self.inicio
        ))

    # Devuelve el siguiente carácter a analizar y avanza la posición
    def advance(self) -> str:
        if self.is_at_end():
            return '\0'
        c = self.fuente[self.actual]
        self.actual += 1
        self.columna += 1
        self.posicion += 1
        return c

    # Verifica si se ha llegado al final del código fuente
    def is_at_end(self) -> bool:
        return self.actual >= len(self.fuente)

    # Verifica si el siguiente carácter coincide con el esperado
    def match(self, expected: str) -> bool:
        if self.is_at_end():
            return False
        if self.fuente[self.actual] != expected:
            return False
        self.actual += 1
        self.columna += 1
        self.posicion += 1
        return True

    # Procesa un identificador o palabra clave
    def identifier(self):
        while self.peek().isalnum() or self.peek() == '_':
            self.advance()

        text = self.fuente[self.inicio:self.actual]

        if text in self.keywords:
            self.add_token(self.keywords[text], text)
        elif text in self.turtle_instructions:
            self.add_token(TokenType.SENTENCIA, text)
        elif text in self.colors:
            self.add_token(TokenType.COLOR, text)
        elif text in self.directions:
            self.add_token(TokenType.DIRECCION, text)
        else:
            self.add_token(TokenType.ID, text)
