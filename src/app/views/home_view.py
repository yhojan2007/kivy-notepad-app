"""Vista principal de Flet: lista de notas y buscador visual."""

from collections.abc import Callable
from datetime import datetime

import flet as ft

COLOR_FONDO = "#FFFFFF"
COLOR_SUPERFICIE = "#F2F3F7"
COLOR_TINTA = "#111318"
COLOR_APAGADO = "#858B99"

MENSAJE_SIN_NOTAS = "Aún no tienes notas.\nToca + para crear la primera."


def _formatear_fecha(fecha: datetime) -> str:
    """Formatea la fecha de modificación como en la interfaz original.

    Args:
        fecha: Marca de tiempo de la nota.

    Returns:
        Texto con el prefijo ``fecha:`` y el formato ``dd/mm/aaaa HH:MM``.
    """
    return f"fecha: {fecha:%d/%m/%Y %H:%M}"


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


class HomeView:
    """Construye la pantalla principal sin conocer el modelo ni la base de datos."""

    def __init__(
        self,
        on_seleccionar: Callable[[str], None],
        on_crear: Callable[[], None],
    ) -> None:
        """Guarda los callbacks y arma los controles una sola vez.

        Args:
            on_seleccionar: Se invoca con el id de la nota elegida.
            on_crear: Se invoca al pulsar el botón de nota nueva.
        """
        self._on_seleccionar = on_seleccionar
        self._on_crear = on_crear
        self._lista = ft.ListView(
            expand=True,
            spacing=12,
            padding=ft.Padding.only(top=4, bottom=110),
        )
        self._vista = self._construir_vista()

    def construir(self) -> ft.View:
        """Devuelve la vista ya construida para apilarla en la navegación.

        Returns:
            Vista de la ruta ``/``.
        """
        return self._vista

    def mostrar_notas(self, notas: list[dict]) -> None:
        """Reemplaza las tarjetas de la lista con los datos recibidos.

        Args:
            notas: Diccionarios con ``id``, ``titulo`` y ``fecha_modificacion``.
        """
        self._lista.controls.clear()
        if not notas:
            self._lista.controls.append(self._mensaje_vacio())
        else:
            for nota in notas:
                self._lista.controls.append(self._tarjeta(nota))
        if _esta_en_pagina(self._lista):
            self._lista.update()

    def _construir_vista(self) -> ft.View:
        """Arma la barra, el buscador inactivo, la lista y el botón flotante.

        Returns:
            Vista lista para mostrarse.
        """
        return ft.View(
            route="/",
            bgcolor=COLOR_FONDO,
            padding=ft.Padding.only(left=20, top=16, right=20, bottom=0),
            spacing=16,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            floating_action_button=ft.FloatingActionButton(
                icon=ft.Icons.ADD,
                bgcolor=COLOR_TINTA,
                foreground_color="#FFFFFF",
                tooltip="Nueva nota",
                on_click=lambda _evento: self._on_crear(),
            ),
            controls=[
                ft.Text(
                    "Notas",
                    size=34,
                    weight=ft.FontWeight.BOLD,
                    color=COLOR_TINTA,
                ),
                self._buscador(),
                self._lista,
            ],
        )

    def _buscador(self) -> ft.Control:
        """Campo de búsqueda visual. El cambio de texto no filtra notas.

        Returns:
            Píldora con el icono y el campo de texto.
        """
        return ft.Container(
            height=52,
            bgcolor=COLOR_SUPERFICIE,
            border_radius=26,
            padding=ft.Padding.only(left=18, right=14),
            content=ft.Row(
                spacing=10,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Icon(ft.Icons.SEARCH, color=COLOR_APAGADO, size=24),
                    ft.TextField(
                        hint_text="Buscar notas",
                        hint_style=ft.TextStyle(color=COLOR_APAGADO, size=17),
                        text_size=17,
                        color=COLOR_TINTA,
                        border=ft.NoInputBorder(),
                        bgcolor=ft.Colors.TRANSPARENT,
                        dense=True,
                        expand=True,
                        cursor_color=COLOR_TINTA,
                        content_padding=ft.Padding.symmetric(horizontal=0, vertical=8),
                        on_change=lambda _evento: None,
                    ),
                ],
            ),
        )

    def _tarjeta(self, nota: dict) -> ft.Control:
        """Crea la píldora de una nota.

        Args:
            nota: Datos ya preparados por el controlador.

        Returns:
            Contenedor clicable con título y fecha.
        """
        nota_id = nota["id"]
        return ft.Container(
            height=88,
            bgcolor=COLOR_SUPERFICIE,
            border_radius=44,
            padding=ft.Padding.only(left=30, top=14, right=24, bottom=14),
            ink=True,
            on_click=lambda _evento, identificador=nota_id: self._on_seleccionar(
                identificador
            ),
            content=ft.Column(
                spacing=2,
                alignment=ft.MainAxisAlignment.CENTER,
                controls=[
                    ft.Text(
                        nota["titulo"],
                        size=20,
                        weight=ft.FontWeight.BOLD,
                        color=COLOR_TINTA,
                        max_lines=1,
                        overflow=ft.TextOverflow.ELLIPSIS,
                    ),
                    ft.Text(
                        _formatear_fecha(nota["fecha_modificacion"]),
                        size=13,
                        color=COLOR_APAGADO,
                    ),
                ],
            ),
        )

    def _mensaje_vacio(self) -> ft.Control:
        """Texto que ocupa la lista cuando no hay notas.

        Returns:
            Contenedor centrado con el mensaje de lista vacía.
        """
        return ft.Container(
            height=120,
            alignment=ft.Alignment.CENTER,
            content=ft.Text(
                MENSAJE_SIN_NOTAS,
                color=COLOR_APAGADO,
                text_align=ft.TextAlign.CENTER,
            ),
        )
