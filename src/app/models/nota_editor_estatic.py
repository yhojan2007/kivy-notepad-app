from collections import deque


class PilaHistorial:
    """Pila de tamaño máximo fijo respaldada por una deque."""

    def __init__(self, tamano_maximo: int) -> None:
        """Inicializa la pila con un límite fijo de elementos."""
        self.tamano_maximo: int = tamano_maximo
        self._elementos: deque[str] = deque(maxlen=tamano_maximo)

    def apilar(self, contenido: str) -> None:
        """Agrega un estado arriba de la pila; si se llena, borra el más antiguo."""
        self._elementos.append(contenido)

    def desapilar(self) -> str | None:
        """Saca y devuelve el estado de arriba de la pila, o None si está vacía."""
        if self.esta_vacia():
            return None
        return self._elementos.pop()

    @property
    def cima(self) -> str | None:
        """Devuelve el estado de arriba sin sacarlo, o None si está vacía."""
        if self.esta_vacia():
            return None
        return self._elementos[-1]

    @property
    def tamano_actual(self) -> int:
        """Devuelve cuántos estados hay guardados en la pila."""
        return len(self._elementos)

    def esta_vacia(self) -> bool:
        """Indica si la pila no tiene elementos."""
        return len(self._elementos) == 0

    def limpiar(self) -> None:
        """Vacía todos los elementos conservando el límite máximo."""
        self._elementos.clear()


class NotaEditorEstatic:
    """Administra el historial de deshacer y rehacer para una nota."""

    def __init__(self, max_historial: int = 100) -> None:
        """Inicializa las pilas de deshacer y rehacer con límite fijo."""
        self.pila_deshacer: PilaHistorial = PilaHistorial(max_historial)
        self.pila_rehacer: PilaHistorial = PilaHistorial(max_historial)

    def iniciar(self, contenido_inicial: str) -> None:
        """Guarda el contenido inicial como base al abrir una nota."""
        self.limpiar_historial()
        self.pila_deshacer.apilar(contenido_inicial)

    def guardar_estado(self, nuevo_contenido: str) -> None:
        """Registra un cambio si es distinto al último estado guardado."""
        if self.pila_deshacer.cima == nuevo_contenido:
            return
        self.pila_deshacer.apilar(nuevo_contenido)
        self.pila_rehacer.limpiar()

    def deshacer(self) -> str | None:
        """Vuelve al estado anterior si hay más de uno (protege el estado base)."""
        if self.pila_deshacer.tamano_actual <= 1:
            return None
        estado_actual = self.pila_deshacer.desapilar()
        if estado_actual is not None:
            self.pila_rehacer.apilar(estado_actual)
        return self.pila_deshacer.cima

    def rehacer(self) -> str | None:
        """Recupera el último estado deshecho si existe en la pila de rehacer."""
        if self.pila_rehacer.esta_vacia():
            return None
        estado_recuperado = self.pila_rehacer.desapilar()
        if estado_recuperado is not None:
            self.pila_deshacer.apilar(estado_recuperado)
        return estado_recuperado

    def clear_historial(self) -> None:
        """Borra por completo el historial de deshacer y rehacer."""
        self.pila_deshacer.limpiar()
        self.pila_rehacer.limpiar()