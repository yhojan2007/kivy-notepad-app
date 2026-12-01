"""Vista Flet del editor de una nota."""

from collections.abc import Callable

import flet as ft

COLOR_FONDO = "#FFFFFF"
COLOR_TINTA = "#111318"
COLOR_APAGADO = "#858B99"
COLOR_PELIGRO = "#D64550"
COLOR_DESACTIVADO = "#C7CBD4"


def _esta_en_pagina(control: ft.Control) -> bool:
    """Indica si el control ya cuelga de una página de Flet.

    Args:
        control: Control que se quiere repintar.

    Returns:
        True si algún ancestro es la página. En ese caso ``update`` es seguro.
    """
    actual: ft.Control | None = control
    vistos: set[int] = set()
    while actual is not None and id(actual) not in vistos:
        vistos.add(id(actual))
        if isinstance(actual, ft.Page):
            return True
        actual = actual.parent
    return False


class EditorView:
    """Construye el editor sin conocer el historial, la lista ni SQLite."""

    def __init__(
        self,
        on_volver: Callable[[], None],
        on_guardar: Callable[[str, str], None],
        on_deshacer: Callable[[], None],
        on_rehacer: Callable[[], None],
        on_eliminar: Callable[[], None],
        on_cambio_contenido: Callable[[str], None],
    ) -> None:
        """Guarda los callbacks y arma los campos del editor.

        Args:
            on_volver: Regresa a la pantalla principal sin guardar.
            on_guardar: Recibe el título y el contenido actuales.
            on_deshacer: Pide al controlador el estado anterior del contenido.
            on_rehacer: Pide al controlador el estado siguiente del contenido.
            on_eliminar: Pide al controlador descartar o borrar la nota.
            on_cambio_contenido: Recibe el texto nuevo del campo de contenido.
        """
        self._on_volver = on_volver
        self._on_guardar = on_guardar
        self._on_deshacer = on_deshacer
        self._on_rehacer = on_rehacer
        self._on_eliminar = on_eliminar
        self._on_cambio_contenido = on_cambio_contenido
        self._titulo = ft.TextField(
            hint_text="Título",
            hint_style=ft.TextStyle(
                color=COLOR_DESACTIVADO,
                size=30,
                weight=ft.FontWeight.BOLD,
            ),
            text_style=ft.TextStyle(
                size=30,
                weight=ft.FontWeight.BOLD,
                color=COLOR_TINTA,
            ),
            text_size=30,
            color=COLOR_TINTA,
            border=ft.NoInputBorder(),
            bgcolor=ft.Colors.TRANSPARENT,
            height=68,
            cursor_color=COLOR_TINTA,
            content_padding=ft.Padding.symmetric(horizontal=8, vertical=12),
        )
        self._contenido = ft.TextField(
            hint_text="Escribe tu nota aquí...",
            hint_style=ft.TextStyle(color=COLOR_DESACTIVADO, size=18),
            text_size=18,
            color=COLOR_TINTA,
            multiline=True,
            expand=True,
            min_lines=8,
            border=ft.NoInputBorder(),
            bgcolor=ft.Colors.TRANSPARENT,
            cursor_color=COLOR_TINTA,
            content_padding=ft.Padding.all(8),
            on_change=self._al_cambiar_contenido,
        )
        self._boton_deshacer = ft.IconButton(
            icon=ft.Icons.UNDO,
            icon_color=COLOR_TINTA,
            disabled_color=COLOR_DESACTIVADO,
            tooltip="Deshacer",
            disabled=True,
            on_click=lambda _evento: self._on_deshacer(),
        )
        self._boton_rehacer = ft.IconButton(
            icon=ft.Icons.REDO,
            icon_color=COLOR_TINTA,
            disabled_color=COLOR_DESACTIVADO,
            tooltip="Rehacer",
            disabled=True,
            on_click=lambda _evento: self._on_rehacer(),
        )
        self._vista = self._construir_vista()

    def construir(self) -> ft.View:
        """Devuelve la vista ya construida para apilarla en la navegación.

        Returns:
            Vista de la ruta ``/editor``.
        """
        return self._vista

    def cargar(self, titulo: str, contenido: str) -> None:
        """Rellena título y contenido al abrir una nota o una nota nueva.

        Args:
            titulo: Texto del campo de título.
            contenido: Texto del campo de contenido.
        """
        self._titulo.value = titulo
        self._contenido.value = contenido
        self._pintar(self._titulo, self._contenido)

    def fijar_contenido(self, texto: str) -> None:
        """Sustituye el contenido, por ejemplo tras deshacer o rehacer.

        Args:
            texto: Contenido que debe quedar visible.
        """
        self._contenido.value = texto
        self._pintar(self._contenido)

    def actualizar_historial(self, puede_deshacer: bool, puede_rehacer: bool) -> None:
        """Enciende o apaga los botones según el estado que informa el controlador.

        Args:
            puede_deshacer: True si hay un cambio de contenido que deshacer.
            puede_rehacer: True si hay un cambio que rehacer.
        """
        self._boton_deshacer.disabled = not puede_deshacer
        self._boton_rehacer.disabled = not puede_rehacer
        self._pintar(self._boton_deshacer, self._boton_rehacer)

    def _construir_vista(self) -> ft.View:
        """Arma la barra de acciones, el título y el contenido.

        Returns:
            Vista del editor.
        """
        return ft.View(
            route="/editor",
            bgcolor=COLOR_FONDO,
            padding=ft.Padding.all(14),
            spacing=6,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            controls=[
                ft.Row(
                    spacing=2,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.IconButton(
                            icon=ft.Icons.ARROW_BACK,
                            icon_color=COLOR_TINTA,
                            tooltip="Volver",
                            on_click=lambda _evento: self._on_volver(),
                        ),
                        ft.Container(expand=True),
                        self._boton_deshacer,
                        self._boton_rehacer,
                        ft.PopupMenuButton(
                            icon=ft.Icons.MORE_VERT,
                            icon_color=COLOR_TINTA,
                            tooltip="Más acciones",
                            items=[
                                ft.PopupMenuItem(
                                    icon=ft.Icons.SAVE,
                                    content="Guardar",
                                    on_click=self._guardar,
                                ),
                                ft.PopupMenuItem(
                                    icon=ft.Icons.DELETE,
                                    content=ft.Text("Eliminar", color=COLOR_PELIGRO),
                                    on_click=self._eliminar,
                                ),
                            ],
                        ),
                    ],
                ),
                self._titulo,
                self._contenido,
            ],
        )

    def _al_cambiar_contenido(self, evento: ft.ControlEvent) -> None:
        """Reenvía el texto tecleado. No decide si entra al historial.

        Args:
            evento: Cambio emitido por el campo de contenido.
        """
        self._on_cambio_contenido(evento.control.value or "")

    def _guardar(self, _evento: ft.ControlEvent) -> None:
        """Entrega al controlador el título y el contenido visibles."""
        self._on_guardar(self._titulo.value or "", self._contenido.value or "")

    def _eliminar(self, _evento: ft.ControlEvent) -> None:
        """Avisa al controlador de que el usuario eligió eliminar."""
        self._on_eliminar()

    def _pintar(self, *controles: ft.Control) -> None:
        """Repinta controles que ya están montados en la página.

        Args:
            *controles: Controles cuyo estado cambió desde el controlador.
        """
        for control in controles:
            if _esta_en_pagina(control):
                control.update()
