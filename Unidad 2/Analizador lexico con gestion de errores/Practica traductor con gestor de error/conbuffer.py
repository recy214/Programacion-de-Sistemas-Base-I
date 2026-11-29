class BufferManager:
    EOF_SENTINEL = '\0'
    
    def __init__(self, source_code: str, buffer_size: int = 8):
        self.source = source_code
        self.N = buffer_size
        self.total_buffer_size = 2 * self.N + 2
        self.buffer = [self.EOF_SENTINEL] * self.total_buffer_size
        
        self.source_ptr = 0
        self.inicio_lexema = 0
        self.avance = 0

# posición de la fuente con la que empieza el contenido de cada mitad
        self.mitad_inicia_en = [None, None]
        
        self._load_half(half_index=0)
    
    def _load_half(self, half_index: int):
        start_in_buffer = 0 if half_index == 0 else (self.N + 1)
        sentinel_pos = self.N if half_index == 0 else (2 * self.N + 1)

# registrar de qué parte de la fuente viene esta mitad
        self.mitad_inicia_en[half_index] = self.source_ptr
        
        chars_read = 0
        for i in range(self.N):
            if self.source_ptr < len(self.source):
                self.buffer[start_in_buffer + i] = self.source[self.source_ptr]
                self.source_ptr += 1
                chars_read += 1
            else:
                self.buffer[start_in_buffer + i] = self.EOF_SENTINEL
        self.buffer[sentinel_pos] = self.EOF_SENTINEL
        print(f" [I/O Disk] Cargada Mitad {half_index} ({chars_read} chars). Búfer: {self.buffer}")
    
    def get_next_char(self) -> str:
        char = self.buffer[self.avance]
        self.avance += 1

        if char == self.EOF_SENTINEL:
            pos = self.avance - 1

# Fin de la mitad 0
            if pos == self.N:

# cargar solo si la mitad 1 NO tiene ya el trozo siguiente
                if self.mitad_inicia_en[1] != self.mitad_inicia_en[0] + self.N:
                    self._load_half(half_index=1)
                    self.avance = self.N + 1
                return self.get_next_char()

# Fin de la mitad 1
            elif pos == 2 * self.N + 1:

# cargar solo si la mitad 0 NO tiene ya el trozo siguiente
                if self.mitad_inicia_en[0] != self.mitad_inicia_en[1] + self.N:
                    self._load_half(half_index=0)
                    self.avance = 0
                return self.get_next_char()
            
# EOF real
            else:
                return self.EOF_SENTINEL

        return char

class BufferManagerContado(BufferManager):
#Mismo administrador de búferes, pero contando las cargas a disco.
    def __init__(self, source_code, buffer_size=8):
        self.cargas = 0 # antes de super().__init__
        super().__init__(source_code, buffer_size)

    def _load_half(self, half_index):
        self.cargas += 1 # 1 acceso por MITAD, no por carácter
        super()._load_half(half_index)

if __name__ == "__main__":
    fuente = "total = contador + 1050; if (x > 0) return;"

    con_buffer = BufferManagerContado(fuente, buffer_size=8)
    while con_buffer.get_next_char() != BufferManager.EOF_SENTINEL:
        pass

    print(f"\nCaracteres en la fuente: {len(fuente)}")
    print(f"Accesos a disco CON búferes: {con_buffer.cargas}")