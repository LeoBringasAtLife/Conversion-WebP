# Convertidor de imagenes a WebP (version optimizada)

Proyecto en Python para convertir imagenes a `.webp` con dos modos de uso:
- Web con Flask (drag and drop, conversion individual y por lotes).
- Script local por carpetas (`entrada/` → `salida_webp/`).

<img src="image/image.png">

## Estructura

- `app.py`: backend principal (Flask).
- `script.py`: conversion por carpetas.
- `requirements.txt`: dependencias.
- `templates/index.html`: vista principal.
- `static/style.css`: estilos.
- `static/main.js`: logica del frontend.
- `entrada/`: imagenes de entrada para el script.
- `salida_webp/`: salida optimizada del script.

## Instalacion

1. Crear entorno virtual:
   `python -m venv venv`
2. Activar entorno virtual:
   - Windows: `venv\Scripts\activate`
3. Instalar dependencias:
   `pip install -r requirements.txt`

## Uso web (Flask)

1. Iniciar servidor:
   `python app.py`
2. Abrir:
   `http://127.0.0.1:5500`
3. Arrastrar una o varias imagenes y convertir.

## Uso por script

1. Colocar imagenes en `entrada/`.
2. Ejecutar:
   `python script.py`
3. Revisar resultados en `salida_webp/`.
