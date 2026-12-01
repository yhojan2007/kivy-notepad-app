"""Controlador de la pantalla principal.

Conecta ``ListaNota`` (y, a través de ella, el repositorio SQLite) con
``HomeView``. La vista no importa el modelo.
"""

from collections.abc import Callable

from app.models.lista_nota import ListaNota
from app.views.home_view import HomeView


class HomeController:
    """Carga las notas, abre el editor y elimina a través de la lista enlazada."""

    def __init__(
        self,
        lista: ListaNota,
        on_abrir_editor: Callable[[str | None], None],
    ) -> None:
        """Crea la vista y deja listo el paso hacia el editor.

        Args:
            lista: Lista doblemente enlazada ya cargada desde el repositorio.
            on_abrir_editor: Navega al editor. ``None`` significa nota nueva.
        """
        self._lista = lista
        self._on_abrir_editor = on_abrir_editor
        self.vista = HomeView(
            on_seleccionar=self.abrir_nota,
            on_crear=self.crear_nueva_nota,
        )

    def refrescar(self) -> None:
        """Vuelve a pintar la lista en el orden de la lista enlazada."""
        self.vista.mostrar_notas(self._lista.obtener_todas_las_notas())

    def abrir_nota(self, nota_id: str) -> None:
        """Pide abrir en el editor la nota seleccionada.

        Args:
            nota_id: Identificador de la nota en la lista.
        """
        self._on_abrir_editor(nota_id)

    def crear_nueva_nota(self) -> None:
        """Pide abrir el editor vacío. La nota se persiste al guardar."""
        self._on_abrir_editor(None)

    def eliminar_nota(self, nota_id: str) -> bool:
        """Quita la nota de la lista y de SQLite.

        Args:
            nota_id: Identificador de la nota que se va a borrar.

        Returns:
            True si la nota existía y fue eliminada.
        """
        return self._lista.eliminar_nota(nota_id)
