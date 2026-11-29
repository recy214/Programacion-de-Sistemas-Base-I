class LectorSinBuffer:
    EOF_SENTINEL = '\0'

    def __init__(self, source_code: str):
        self.source = source_code
        self.inicio_lexema = 0
        self.avance = 0
        self.accesos_a_disco = 0 # contador para evidenciar el costo

    def _leer_de_disco(self, pos: int) -> str:
        # ╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔═══════════════════════════════════════════════════════════════════════
        # ╚╚╚╚╚╚╚╚╚╚╚╚╚╚╚╚╚╚╚╚╚╚╚╚╚╚╚╚╚╚╚╚╚╚╚╝

        # ╔╔╔╔╔╔╔╔╔╔╔
        # ╔ AQUÍ ESTÁ LA INEFICIENCIA ╔
        # ╔ Cada carácter requiere su propio acceso al disco ╔
        # ╔ (en un archivo real: seek + read de 1 byte, es decir, ╔
        # ╔ una llamada al sistema operativo POR CARÁCTER). ╔
        # ╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔╔
        self.accesos_a_disco += 1
        if pos < len(self.source):
            return self.source[pos]
        return self.EOF_SENTINEL

    def get_next_char(self) -> str:
        char = self._leer_de_disco(self.avance) # 1 acceso por carácter
        self.avance += 1
        return char

if __name__ == "__main__":
    fuente = "total = contador + 1050; if (x > 0) return;"
    sin_buffer = LectorSinBuffer(fuente)
    while sin_buffer.get_next_char() != LectorSinBuffer.EOF_SENTINEL:
        pass

    print(f"\nCaracteres en la fuente: {len(fuente)}")
    print(f"Accesos a disco SIN búferes: {sin_buffer.accesos_a_disco}")