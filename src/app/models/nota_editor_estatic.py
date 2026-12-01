"""Historial undo/redo con pilas de tamaño fijo (``collections.deque``).

Expone la misma interfaz pública que ``nota_editor.NotaEditor`` para poder
intercambiar ambos en el controlador con ``NotaEditor(100)``.
"""

from collections import deque


class _Tope:
    """Compatibilidad con la pila enlazada: el controlador/editor leen ``.contenido``."""

    def __init__(self, contenido: str) -> None:
        self.contenido: str = contenido


class PilaHistorial:
    """Pila de tamaño máximo fijo respaldada por una deque."""

    def __init__(self, max_size: int) -> None:
        """Inicializa la pila con un límite fijo de elementos.

        Args:
            max_size: Cantidad máxima de estados (igual que en la versión enlazada).
        """
        self.max_size: int = max_size
        self._elementos: deque[str] = deque(maxlen=max_size)

    def push(self, contenido: str) -> None:
        """Agrega un estado arriba de la pila; si se llena, borra el más antiguo.

        Args:
            contenido: Texto a guardar en la cima.
        """
        self._elementos.append(contenido)

    def pop(self) -> str | None:
        """Saca y devuelve el estado de arriba de la pila, o None si está vacía.

        Returns:
            Contenido del tope, o None si no hay elementos.
        """
        if self.es_vacia():
            return None
        return self._elementos.pop()

    @property
    def tope(self) -> _Tope | None:
        """Cima de la pila con atributo ``contenido``, o None si está vacía.

        Returns:
            Objeto compatible con ``NodoEstado.contenido`` de la otra implementación.
        """
        if self.es_vacia():
            return None
        return _Tope(self._elementos[-1])

    @property
    def actual_size(self) -> int:
        """Cantidad de estados guardados.

        Returns:
            Tamaño actual de la pila.
        """
        return len(self._elementos)

    def es_vacia(self) -> bool:
        """Indica si la pila no tiene elementos.

        Returns:
            True si no hay estados.
        """
        return len(self._elementos) == 0

    def clear(self) -> None:
        """Vacía todos los elementos conservando el límite máximo."""
        self._elementos.clear()


class NotaEditor:
    """Maneja el historial de deshacer/rehacer para una nota (pilas estáticas)."""

    def __init__(self, max_history: int = 100) -> None:
        """Inicializa las pilas de deshacer y rehacer con límite fijo.

        Args:
            max_history: Tamaño máximo de cada pila (misma firma que la versión enlazada).
        """
        self.undo_stack = PilaHistorial(max_history)
        self.redo_stack = PilaHistorial(max_history)

    def iniciar(self, contenido_inicial: str) -> None:
        """Llamar al abrir una nota: el estado inicial queda como base.

        Args:
            contenido_inicial: Texto con el que arranca el historial.
        """
        self.clear_historial()
        self.undo_stack.push(contenido_inicial)

    def guardar_estado(self, nuevo_contenido: str) -> None:
        """Registra un cambio si es distinto al último estado guardado.

        Args:
            nuevo_contenido: Contenido actual del editor.
        """
        if self.undo_stack.tope and self.undo_stack.tope.contenido == nuevo_contenido:
            return
        self.undo_stack.push(nuevo_contenido)
        self.redo_stack.clear()

    def deshacer(self) -> str | None:
        """Vuelve al estado anterior si hay más de uno (protege el estado base).

        Returns:
            Contenido restaurado, o None si no se puede deshacer.
        """
        if self.undo_stack.actual_size <= 1:
            return None
        contenido = self.undo_stack.pop()
        if contenido is not None:
            self.redo_stack.push(contenido)
        tope = self.undo_stack.tope
        return tope.contenido if tope is not None else None

    def rehacer(self) -> str | None:
        """Recupera el último estado deshecho.

        Returns:
            Contenido reaplicado, o None si la pila de rehacer está vacía.
        """
        if self.redo_stack.es_vacia():
            return None
        contenido = self.redo_stack.pop()
        if contenido is not None:
            self.undo_stack.push(contenido)
        return contenido

    def clear_historial(self) -> None:
        """Borra por completo el historial de deshacer y rehacer."""
        self.undo_stack.clear()
        self.redo_stack.clear()


# Alias por si algún import antiguo usa el nombre anterior.
NotaEditorEstatic = NotaEditor
