"""Punto de entrada de la aplicación Notepad en Flet.

Instancia el repositorio SQLite, la lista enlazada y los controladores MVC,
y configura la navegación entre la pantalla principal y el editor.
"""

import os

import flet as ft

from app.controllers.editor_controller import EditorController
from app.controllers.home_controller import HomeController
from app.data.nota_repositorio import NotaRepositorio
from app.models.lista_nota import ListaNota

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RUTA_HOME = "/"
RUTA_EDITOR = "/editor"
ANCHO_VENTANA = 360
ALTO_VENTANA = 700
COLOR_FONDO = "#FFFFFF"


def carpeta_datos_app() -> str:
    """Devuelve un directorio escribible para ``notas.db``.

    En apps empaquetadas con ``flet build``, Flutter define
    ``FLET_APP_STORAGE_DATA`` (válido en Android). En desarrollo local se usa
    ``user_data/`` en la raíz del proyecto.

    Returns:
        Ruta absoluta de la carpeta de datos.
    """
    empaquetada = os.environ.get("FLET_APP_STORAGE_DATA")
    if empaquetada:
        return empaquetada
    raiz_proyecto = (
        os.path.dirname(BASE_DIR)
        if os.path.basename(BASE_DIR).lower() == "src"
        else BASE_DIR
    )
    return os.path.join(raiz_proyecto, "user_data")


def main(page: ft.Page) -> None:
    """Configura la ventana, los modelos y la navegación entre vistas.

    Args:
        page: Página raíz que Flet crea al arrancar la aplicación.
    """
    carpeta_datos = carpeta_datos_app()
    os.makedirs(carpeta_datos, exist_ok=True)
    repositorio = NotaRepositorio(os.path.join(carpeta_datos, "notas.db"))
    lista = ListaNota(repositorio)
    editor_ref: list[EditorController] = []
    base_cerrada = False

    def abrir_editor(nota_id: str | None) -> None:
        """Abre el editor y cambia a su ruta.

        Args:
            nota_id: Id de una nota existente, o ``None`` para una nota nueva.
        """
        editor_ref[0].abrir(nota_id)
        page.navigate(RUTA_EDITOR)

    def volver_home() -> None:
        """Recarga la lista y regresa a la ruta principal sin guardar."""
        home.refrescar()
        page.navigate(RUTA_HOME)

    def cerrar_repositorio() -> None:
        """Cierra SQLite una sola vez, aunque lleguen varios avisos de cierre."""
        nonlocal base_cerrada
        if base_cerrada:
            return
        base_cerrada = True
        repositorio.cerrar()

    home = HomeController(lista, abrir_editor)
    editor = EditorController(lista, volver_home, home.eliminar_nota)
    editor_ref.append(editor)

    def al_cambiar_ruta(evento: ft.RouteChangeEvent | None = None) -> None:
        """Reconstruye la pila de vistas según la ruta actual.

        Args:
            evento: Aviso de Flet. Si falta, se usa la ruta que ya tiene la página.
        """
        ruta = evento.route if evento is not None else (page.route or RUTA_HOME)
        if ruta != RUTA_EDITOR:
            home.refrescar()
        page.views.clear()
        page.views.append(home.vista.construir())
        if ruta == RUTA_EDITOR:
            page.views.append(editor.vista.construir())
        page.update()

    async def al_retirar_vista(evento: ft.ViewPopEvent) -> None:
        """Atiende el retroceso del sistema y deja visible la vista anterior.

        Args:
            evento: Vista que Flet está retirando de la pila.
        """
        if evento.view is not None and evento.view in page.views:
            page.views.remove(evento.view)
        home.refrescar()
        destino = page.views[-1].route if page.views else RUTA_HOME
        await page.push_route(destino)

    def al_evento_ventana(evento: ft.WindowEvent) -> None:
        """Cierra la base cuando el usuario cierra la ventana de escritorio.

        Args:
            evento: Evento nativo de la ventana.
        """
        if evento.type != ft.WindowEventType.CLOSE:
            return
        cerrar_repositorio()
        page.window.prevent_close = False
        page.run_task(page.window.close)

    def al_desconectar(_evento: ft.ControlEvent) -> None:
        """Cierra la base si la sesión web se corta."""
        cerrar_repositorio()

    page.title = "Notas"
    page.bgcolor = COLOR_FONDO
    page.on_route_change = al_cambiar_ruta
    page.on_view_pop = al_retirar_vista
    page.on_disconnect = al_desconectar
    if not page.web:
        page.window.width = ANCHO_VENTANA
        page.window.height = ALTO_VENTANA
        page.window.prevent_close = True
        page.window.on_event = al_evento_ventana

    if (page.route or RUTA_HOME) == RUTA_EDITOR:
        editor.abrir(None)
    al_cambiar_ruta()


if __name__ == "__main__":
    assets = os.path.join(BASE_DIR, "assets")
    ft.run(main, assets_dir=assets if os.path.isdir(assets) else None)
