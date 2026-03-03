import os
import zipfile
from io import BytesIO
from pathlib import Path

from flask import Flask, jsonify, render_template, request, send_file
from PIL import Image, UnidentifiedImageError
from werkzeug.utils import secure_filename

# Límite de seguridad crítico: Evita ataques de "Decompression Bombs"
# Configuramos un máximo de ~100 Megapíxeles por imagen
Image.MAX_IMAGE_PIXELS = 100_000_000

app = Flask(__name__)
# Aumentamos el límite de subida para soportar múltiples archivos (50 MB)
app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024

# Lista centralizada de formatos soportados
ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff", ".gif", ".webp"}

def is_valid_extension(filename):
    return Path(filename).suffix.lower() in ALLOWED_EXTENSIONS

@app.get("/")
def index():
    return render_template("index.html")

@app.post("/convert")
def convert():
    # Soportamos múltiples archivos bajo el nombre 'images'
    uploaded_files = request.files.getlist("images")
    # Capturamos la calidad solicitada por el usuario (por defecto 85)
    quality = request.form.get("quality", 85, type=int)

    if not uploaded_files or uploaded_files[0].filename == "":
        return jsonify({"error": "No se recibió ninguna imagen."}), 400

    # Filtramos para asegurar que procesamos extensiones permitidas
    valid_files = [f for f in uploaded_files if is_valid_extension(f.filename)]
    if not valid_files:
        return jsonify({"error": "Ningún formato soportado válido."}), 400

    try:
        # Modo: Conversión de UNA sola imagen
        if len(valid_files) == 1:
            file = valid_files[0]
            image = Image.open(file.stream)
            image.verify()  # Validación estricta del archivo (Lee headers reales)
            
            # verify() mueve el puntero del archivo, lo reiniciamos para poder leerlo
            file.stream.seek(0)
            image = Image.open(file.stream)

            output = BytesIO()
            # method=6 para máxima compresión WebP. exif=b"" limpia metadatos por privacidad.
            # PIL maneja automáticamente el canal Alfa para transparencias al guardar en WEBP.
            image.save(output, format="WEBP", quality=quality, method=6, exif=b"")
            output.seek(0)

            original_name = secure_filename(file.filename)
            download_name = f"{Path(original_name).stem}.webp"

            return send_file(
                output,
                mimetype="image/webp",
                as_attachment=True,
                download_name=download_name,
            )
            
        # Modo: Conversión BATCH (Múltiples imágenes → Archivo ZIP)
        else:
            memory_file = BytesIO()
            with zipfile.ZipFile(memory_file, 'w', zipfile.ZIP_DEFLATED) as zf:
                for file in valid_files:
                    try:
                        image = Image.open(file.stream)
                        image.verify()
                        file.stream.seek(0)
                        image = Image.open(file.stream)
                        
                        img_byte_arr = BytesIO()
                        image.save(img_byte_arr, format="WEBP", quality=quality, method=6, exif=b"")
                        img_byte_arr.seek(0)
                        
                        original_name = secure_filename(file.filename)
                        webp_name = f"{Path(original_name).stem}.webp"
                        zf.writestr(webp_name, img_byte_arr.read())
                    except Exception as e:
                        print(f"Error procesando {file.filename}: {e}")
                        continue # Ignoramos la imagen fallida y seguimos con el resto
            
            memory_file.seek(0)
            return send_file(
                memory_file,
                mimetype="application/zip",
                as_attachment=True,
                download_name="imagenes_optimizadas_webp.zip",
            )

    except UnidentifiedImageError:
        return jsonify({"error": "El archivo o su contenido real no es una imagen válida."}), 400
    except Image.DecompressionBombError:
        return jsonify({"error": "La imagen es demasiado grande (Decompression Bomb detectada)."}), 400
    except OSError:
        return jsonify({"error": "Error del sistema al convertir la imagen."}), 500


if __name__ == "__main__":
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "5500"))
    print(f"Servidor iniciado en: http://127.0.0.1:{port}")
    app.run(host=host, port=port, debug=False)
