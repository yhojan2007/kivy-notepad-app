"""Controlador del editor.

Conecta ``NotaEditor`` (pilas de deshacer/rehacer) y ``ListaNota`` con
``EditorView``. Guardar y borrar pasan por la lista, que ya escribe en SQLite.
"""

from collections.abc import Callable

from app.models.lista_nota import ListaNota
from app.models.nota_editor import NotaEditor
from app.models.nota_editor_estatic import NotaEditorEstatic
from app.views.editor_view import EditorView


class EditorController:
    """Historial de contenido, guardado y regreso a la pantalla principal."""

    def __init__(
        self,
        lista: ListaNota,
        on_volver: Callable[[], None],
        on_eliminar: Callable[[str], bool],
    ) -> None:
        """Crea el historial y la vista del editor.

        Args:
            lista: Misma lista que usa la pantalla principal.
            on_volver: Regresa a la ruta principal. No guarda por sí mismo.
            on_eliminar: Borra una nota ya persistida. Lo resuelve el controlador
                principal, que es dueño de las bajas.
        """
        self._lista = lista
        self._on_volver = on_volver
        self._on_eliminar = on_eliminar
        self._historial = NotaEditor(100)
        self.nota_id_actual: str | None = None
        self._bloqueo_edicion = False
        self.vista = EditorView(
            on_volver=self._on_volver,
            on_guardar=self.guardar,
            on_deshacer=self.deshacer,
            on_rehacer=self.rehacer,
            on_eliminar=self.eliminar,
            on_cambio_contenido=self.al_cambiar_contenido,
        )

    def abrir(self, nota_id: str | None) -> None:
        """Prepara el editor para una nota existente o para una nota nueva.

        Args:
            nota_id: Id de la nota. ``None`` abre el editor en blanco.
        """
        self.nota_id_actual = nota_id
        titulo = ""
        contenido = ""
        if nota_id is not None:
            nota = self._lista.buscar_nota_por_id(nota_id)
            if nota is None:
                self.nota_id_actual = None
            else:
                titulo = nota.titulo
                contenido = nota.contenido
        self._bloqueo_edicion = True
        try:
            self.vista.cargar(titulo, contenido)
        finally:
            self._bloqueo_edicion = False
        self._historial.iniciar(contenido)
        self._actualizar_botones()

    def al_cambiar_contenido(self, texto: str) -> None:
        """Registra un cambio de contenido hecho por el usuario.

        Args:
            texto: Contenido actual del campo. El título no entra al historial.
        """
        if self._bloqueo_edicion:
            return
        self._historial.guardar_estado(texto)
        self._actualizar_botones()

    def deshacer(self) -> None:
        """Restaura el contenido anterior si la pila tiene más que el estado base."""
        texto = self._historial.deshacer()
        if texto is not None:
            self._aplicar_contenido(texto)
        self._actualizar_botones()

    def rehacer(self) -> None:
        """Reaplica el contenido que se había deshecho."""
        texto = self._historial.rehacer()
        if texto is not None:
            self._aplicar_contenido(texto)
        self._actualizar_botones()

    def guardar(self, titulo: str, contenido: str) -> None:
        """Persiste la nota y vuelve al inicio.

        Una nota nueva sin título y sin contenido no se guarda. Si el título
        queda en blanco se usa ``Sin título``.

        Args:
            titulo: Título tal como está en el campo.
            contenido: Contenido tal como está en el campo.
        """
        titulo_limpio = titulo.strip()
        if self.nota_id_actual is None and not titulo_limpio and not contenido.strip():
            self._on_volver()
            return
        titulo_final = titulo_limpio or "Sin título"
        if self.nota_id_actual is None:
            self.nota_id_actual = self._lista.crear_nota(titulo_final, contenido)
        else:
            self._lista.editar_nota(self.nota_id_actual, titulo_final, contenido)
        self._on_volver()

    def eliminar(self) -> None:
        """Borra la nota abierta si ya existe y vuelve al inicio.

        Una nota nueva solo se descarta: no hay fila que quitar de SQLite.
        """
        if self.nota_id_actual is not None:
            self._on_eliminar(self.nota_id_actual)
            self.nota_id_actual = None
        self._on_volver()

    def _aplicar_contenido(self, texto: str) -> None:
        """Escribe contenido en la vista sin contarlo como edición del usuario.

        Args:
            texto: Contenido devuelto por la pila de historial.
        """
        self._bloqueo_edicion = True
        try:
            self.vista.fijar_contenido(texto)
        finally:
            self._bloqueo_edicion = False

    def _actualizar_botones(self) -> None:
        """Sincroniza los botones con el tamaño de las pilas."""
        puede_deshacer = self._historial.undo_stack.actual_size > 1
        puede_rehacer = not self._historial.redo_stack.es_vacia()
        self.vista.actualizar_historial(puede_deshacer, puede_rehacer)
