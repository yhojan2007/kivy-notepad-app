# Notepad — Notas con estructuras de datos personalizadas

Aplicación de notas en **Python** con interfaz **Flet** y arquitectura **MVC**. Proyecto académico para practicar **estructuras de datos y algoritmos**: la lógica en memoria usa TDA propios (lista doblemente enlazada y pilas). La persistencia es **SQLite**.

## Características

1. **Organización de notas (Move-To-Front / `ListaNota`)**  
   Lista doblemente enlazada. Al crear o editar una nota, pasa a la cabeza según su fecha de modificación.

2. **Deshacer y rehacer (`NotaEditor` / `PilaHistorial`)**  
   Pilas con lista doblemente enlazada (`fondo` / `tope`), hasta 100 estados.

3. **Persistencia (`NotaRepositorio`)**  
   SQLite (`notas.db`). En escritorio: `user_data/`. En Android (APK): carpeta de datos de la app (`FLET_APP_STORAGE_DATA`).

4. **Índice de títulos (`Trie` / `IndiceTitulos`)**  
   Existe en el modelo. El campo «Buscar notas» de la UI aún no está conectado.

5. **Interfaz MVC con Flet**  
   Vistas solo dibujan; controladores usan el modelo. Rutas `/` y `/editor`.

## Estructura del proyecto

```text
Notepad/
├── pyproject.toml                 # Metadatos y config de flet build
├── requirements.txt
├── README.md
└── src/
    ├── main.py                    # Punto de entrada
    ├── assets/
    │   └── icon.svg               # Icono de la app (Android / escritorio)
    └── app/
        ├── controllers/
        ├── data/
        ├── models/
        └── views/
```

## Requisitos

- Python 3.10 o superior
- pip

Para generar el APK también hace falta espacio en disco y red la primera vez (Flet puede descargar Flutter, JDK 17 y Android SDK).

## Instalación y ejecución (escritorio)

```bash
python -m venv venv
```

Windows:

```bash
venv\Scripts\activate
```

macOS / Linux:

```bash
source venv/bin/activate
```

```bash
pip install -r requirements.txt
python src/main.py
```

También puedes usar:

```bash
flet run
```

## Generar el APK (Android)

Desde la raíz del proyecto, con el entorno virtual activado:

```bash
flet build apk
```

La primera compilación puede tardar mucho. Al terminar, los APK quedan en:

```text
build/apk/
```

Con `split_per_abi = true` en `pyproject.toml` se genera un APK por arquitectura. En la mayoría de teléfonos actuales usa el de **`arm64-v8a`**.

### Otras opciones

```bash
# Más detalle en la consola
flet build apk -v

# Paquete para Google Play
flet build aab

# Limpiar caché de compilación si algo falla
flet clean
```

Documentación: [Packaging for Android](https://flet.dev/docs/publish/android/).

### Instalar en el teléfono

1. Copia el `.apk` al móvil.
2. Permite instalar desde orígenes desconocidos.
3. Ábrelo e instálalo.

## Uso

1. La pantalla principal lista las notas de la más reciente a la más antigua.
2. El botón `+` abre el editor vacío.
3. Deshacer / rehacer actúan sobre el contenido; el menú guarda o elimina.
4. Una nota nueva vacía no se guarda. Título en blanco al guardar → «Sin título».

## Propósito académico

Aplica punteros explícitos (`anterior` / `siguiente`), TDA propios y MVC en una interfaz gráfica, sin ORM para la lógica en memoria.

## [COMPLETAR: objetivo de negocio o tema específico de la materia]

---

## Pendientes de documentación

- [ ] Objetivo de negocio o pregunta de investigación de la asignatura
- [ ] Autor(es) / equipo y fecha de entrega
- [ ] Licencia del proyecto
- [ ] Capturas de pantalla
- [ ] Conectar el buscador de la UI con `IndiceTitulos` / `buscar_por_titulo`
