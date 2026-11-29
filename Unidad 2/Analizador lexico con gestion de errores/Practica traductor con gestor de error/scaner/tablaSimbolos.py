"""
Tabla de símbolos para el lenguaje tipo "turtle".

Ubicación sugerida:  traductor/symbols/symbol_table.py
Se integra con tu ErrorHandler (catálogo ERRORES_SEMANTICOS) y con los Token
que produce el Scanner.
"""
from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Any, Dict, List, Optional

from error.error_types import ErrorCode, ERRORES_SEMANTICOS, FaseError, NivelError
from error.error_handler import ErrorHandler
from TokenTypes import TokenType

# ---------------------------------------------------------------------------
# Errores semánticos extra (se registran en tu catálogo sin tocar error_types)
# ---------------------------------------------------------------------------
ERRORES_SEMANTICOS.setdefault(
    "REDECLARED_SYMBOL",
    ErrorCode("E005", "Símbolo ya declarado en este ámbito", NivelError.ERROR, FaseError.SEMANTICO),
)
ERRORES_SEMANTICOS.setdefault(
    "ASSIGN_TO_BUILTIN",
    ErrorCode("E006", "No se puede reasignar una instrucción predefinida", NivelError.ERROR, FaseError.SEMANTICO),
)


class TipoDato(Enum):
    NUMERO = auto()
    CADENA = auto()
    BOOLEANO = auto()
    COLOR = auto()
    DIRECCION = auto()
    DESCONOCIDO = auto()   # aún no se puede inferir
    NINGUNO = auto()       # instrucciones/funciones sin retorno


class CategoriaSimbolo(Enum):
    VARIABLE = auto()
    FUNCION = auto()
    PARAMETRO = auto()
    INSTRUCCION = auto()   # instrucciones predefinidas de turtle (avanzar, girar...)


# Mapeo token literal -> tipo de dato (útil para inferir tipos)
TIPO_POR_TOKEN = {
    TokenType.NUMERO: TipoDato.NUMERO,
    TokenType.CADENA: TipoDato.CADENA,
    TokenType.BOOLEANO: TipoDato.BOOLEANO,
    TokenType.COLOR: TipoDato.COLOR,
    TokenType.DIRECCION: TipoDato.DIRECCION,
}


@dataclass
class Simbolo:
    nombre: str
    categoria: CategoriaSimbolo
    tipo: TipoDato = TipoDato.DESCONOCIDO
    nivel_ambito: int = 0
    linea: int = 0
    columna: int = 0
    inicializado: bool = False
    valor: Any = None
    parametros: List[str] = field(default_factory=list)   # solo para funciones/instrucciones
    usos: List[tuple] = field(default_factory=list)       # [(linea, columna), ...]

    def __str__(self) -> str:
        return (f"{self.nombre:<18} {self.categoria.name:<12} {self.tipo.name:<12} "
                f"ámbito={self.nivel_ambito} L{self.linea}:C{self.columna} "
                f"init={'sí' if self.inicializado else 'no'}")


class Ambito:
    """Un ámbito (scope) con referencia a su padre."""

    def __init__(self, nombre: str, nivel: int, padre: Optional["Ambito"] = None):
        self.nombre = nombre
        self.nivel = nivel
        self.padre = padre
        self.simbolos: Dict[str, Simbolo] = {}


class TablaSimbolos:
    def __init__(self, error_handler: Optional[ErrorHandler] = None):
        self.error_handler = error_handler if error_handler is not None else ErrorHandler()
        self.global_ambito = Ambito("global", 0)
        self.actual = self.global_ambito
        self._historial: List[Ambito] = [self.global_ambito]   # para volcar la tabla al final
        self._cargar_predefinidos()

    # -------------------- ámbitos --------------------
    def entrar_ambito(self, nombre: str = "bloque") -> Ambito:
        nuevo = Ambito(nombre, self.actual.nivel + 1, self.actual)
        self.actual = nuevo
        self._historial.append(nuevo)
        return nuevo

    def salir_ambito(self) -> None:
        if self.actual.padre is None:
            raise RuntimeError("No se puede salir del ámbito global")
        self.actual = self.actual.padre

    # -------------------- operaciones --------------------
    def declarar(self, nombre: str, categoria: CategoriaSimbolo, linea: int = 0, columna: int = 0,
                 tipo: TipoDato = TipoDato.DESCONOCIDO, inicializado: bool = False,
                 valor: Any = None, parametros: Optional[List[str]] = None,
                 posicion: int = 0) -> Optional[Simbolo]:
        """Declara un símbolo en el ámbito actual. Reporta E005 si ya existe."""
        previo = self.actual.simbolos.get(nombre)
        if previo is not None:
            self.error_handler.report(
                ERRORES_SEMANTICOS["REDECLARED_SYMBOL"],
                f"'{nombre}' ya fue declarado en este ámbito (línea {previo.linea})",
                linea, columna, posicion,
            )
            return None
        simbolo = Simbolo(nombre, categoria, tipo, self.actual.nivel, linea, columna,
                          inicializado, valor, parametros or [])
        self.actual.simbolos[nombre] = simbolo
        return simbolo

    def buscar(self, nombre: str) -> Optional[Simbolo]:
        """Busca desde el ámbito actual hacia arriba (resolución léxica)."""
        ambito: Optional[Ambito] = self.actual
        while ambito is not None:
            if nombre in ambito.simbolos:
                return ambito.simbolos[nombre]
            ambito = ambito.padre
        return None

    def buscar_local(self, nombre: str) -> Optional[Simbolo]:
        return self.actual.simbolos.get(nombre)

    def usar(self, nombre: str, linea: int, columna: int, posicion: int = 0) -> Optional[Simbolo]:
        """Registra el uso de un símbolo. Reporta E001 si no existe y E004 si no está inicializado."""
        simbolo = self.buscar(nombre)
        if simbolo is None:
            self.error_handler.report(
                ERRORES_SEMANTICOS["UNDEFINED_VARIABLE"],
                f"Variable no definida: '{nombre}'", linea, columna, posicion,
            )
            return None
        simbolo.usos.append((linea, columna))
        if simbolo.categoria in (CategoriaSimbolo.VARIABLE, CategoriaSimbolo.PARAMETRO) \
                and not simbolo.inicializado:
            self.error_handler.report(
                ERRORES_SEMANTICOS["USE_BEFORE_INICIALIZATION"],
                f"'{nombre}' se usa antes de ser inicializada", linea, columna, posicion,
            )
        return simbolo

    def asignar(self, nombre: str, tipo: TipoDato, linea: int, columna: int,
                valor: Any = None, posicion: int = 0) -> Optional[Simbolo]:
        """
        Asignación `x = expr`. Si la variable no existe en ningún ámbito visible
        se declara en el ámbito actual (declaración implícita). Si existe y el tipo
        es distinto, reporta E002.
        """
        simbolo = self.buscar(nombre)
        if simbolo is None:
            return self.declarar(nombre, CategoriaSimbolo.VARIABLE, linea, columna,
                                 tipo=tipo, inicializado=True, valor=valor, posicion=posicion)
        if simbolo.categoria in (CategoriaSimbolo.INSTRUCCION, CategoriaSimbolo.FUNCION):
            self.error_handler.report(
                ERRORES_SEMANTICOS["ASSIGN_TO_BUILTIN"],
                f"'{nombre}' no puede usarse como variable", linea, columna, posicion,
            )
            return None
        if (simbolo.tipo not in (TipoDato.DESCONOCIDO, tipo)
                and tipo != TipoDato.DESCONOCIDO):
            self.error_handler.report(
                ERRORES_SEMANTICOS["TYPE_MISMATCH"],
                f"'{nombre}' es {simbolo.tipo.name} y se le asigna {tipo.name}",
                linea, columna, posicion,
            )
            return simbolo
        if simbolo.tipo == TipoDato.DESCONOCIDO:
            simbolo.tipo = tipo
        simbolo.inicializado = True
        simbolo.valor = valor
        return simbolo

    # -------------------- predefinidos --------------------
    def _cargar_predefinidos(self) -> None:
        """Instrucciones de turtle: viven en el ámbito global con aridad conocida."""
        con_argumento = ['avanzar', 'retroceder', 'derecha', 'izquierda', 'girar', 'velocidad',
                         'circulo', 'grosor_lapiz', 'grosor', 'color_lapiz', 'rellenar_color',
                         'poner_x', 'poner_y', 'escribir', 'forma']
        dos_argumentos = ['posicionar']
        sin_argumento = ['bajar_lapiz', 'levantar_lapiz', 'comenzar_relleno', 'terminar_relleno',
                         'reiniciar', 'limpiar', 'mostrar_tortuga', 'ocultar_tortuga']
        for n in con_argumento:
            self._predef(n, ['valor'])
        for n in dos_argumentos:
            self._predef(n, ['x', 'y'])
        for n in sin_argumento:
            self._predef(n, [])

    def _predef(self, nombre: str, params: List[str]) -> None:
        self.global_ambito.simbolos[nombre] = Simbolo(
            nombre, CategoriaSimbolo.INSTRUCCION, TipoDato.NINGUNO, 0, 0, 0, True,
            parametros=params)

    # -------------------- depuración --------------------
    def volcar(self, incluir_predefinidos: bool = False) -> str:
        lineas = ["=== TABLA DE SÍMBOLOS ==="]
        for ambito in self._historial:
            simbolos = [s for s in ambito.simbolos.values()
                        if incluir_predefinidos or s.categoria != CategoriaSimbolo.INSTRUCCION]
            if not simbolos:
                continue
            lineas.append(f"\n-- Ámbito '{ambito.nombre}' (nivel {ambito.nivel}) --")
            lineas.extend(f"  {s}" for s in simbolos)
        return "\n".join(lineas)


# ---------------------------------------------------------------------------
# Constructor provisional a partir de tokens (hasta que exista el parser)
# ---------------------------------------------------------------------------
class ConstructorTablaSimbolos:
    """
    Recorre la lista de tokens del Scanner y llena la tabla:
      funcion ID           -> declara función
      para ID ...          -> declara variable de control (inicializada)
      ID = <literal|ID>    -> asignación (declara o actualiza)
      ID (en otro lugar)   -> uso (valida que exista e inicializada)
    Cuando tengas el parser, estas mismas llamadas (declarar/asignar/usar,
    entrar_ambito/salir_ambito) se hacen desde los nodos del AST.
    """

    def __init__(self, tabla: TablaSimbolos):
        self.tabla = tabla

    def construir(self, tokens: list) -> TablaSimbolos:
        i, n = 0, len(tokens)
        while i < n:
            t = tokens[i]
            sig = tokens[i + 1] if i + 1 < n else None

            if t.type == TokenType.FUNCION and sig is not None and sig.type == TokenType.ID:
                self.tabla.declarar(sig.value, CategoriaSimbolo.FUNCION, sig.linea, sig.columna,
                                    tipo=TipoDato.NINGUNO, inicializado=True, posicion=sig.posicion)
                i += 2
                continue

            if t.type == TokenType.PARA and sig is not None and sig.type == TokenType.ID:
                self.tabla.asignar(sig.value, TipoDato.NUMERO, sig.linea, sig.columna,
                                   posicion=sig.posicion)
                i += 2
                continue

            if t.type == TokenType.ID:
                if sig is not None and sig.type == TokenType.ASIGNACION:
                    valor = tokens[i + 2] if i + 2 < n else None
                    tipo, val = self._tipo_de(valor)
                    self.tabla.asignar(t.value, tipo, t.linea, t.columna, val, t.posicion)
                    i += 2
                    continue
                self.tabla.usar(t.value, t.linea, t.columna, t.posicion)
            i += 1
        return self.tabla

    def _tipo_de(self, tok):
        if tok is None:
            return TipoDato.DESCONOCIDO, None
        if tok.type in TIPO_POR_TOKEN:
            return TIPO_POR_TOKEN[tok.type], tok.value
        if tok.type == TokenType.ID:
            s = self.tabla.buscar(tok.value)
            return (s.tipo if s else TipoDato.DESCONOCIDO), None
        return TipoDato.DESCONOCIDO, None