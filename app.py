import os
import zipfile
from io import BytesIO
from pathlib import Path

from flask import Flask, jsonify, render_template, request, send_file
from PIL import Image, UnidentifiedImageError
from werkzeug.utils import secure_filename

Image.MAX_IMAGE_PIXELS = 100_000_000

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024

ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff", ".gif", ".webp"}

def is_valid_extension(filename):
    return Path(filename).suffix.lower() in ALLOWED_EXTENSIONS

@app.get("/")
def index():
    return render_template("index.html")

@app.post("/convert")
def convert():
    uploaded_files = request.files.getlist("images")
    quality = request.form.get("quality", 80, type=int)

    if not uploaded_files or uploaded_files[0].filename == "":
        return jsonify({"error": "No se recibió ninguna imagen."}), 400

    valid_files = [f for f in uploaded_files if is_valid_extension(f.filename)]
    if not valid_files:
        return jsonify({"error": "Ningún formato soportado válido."}), 400

    try:
        if len(valid_files) == 1:
            file = valid_files[0]
            image = Image.open(file.stream)
            image.verify()
            
            file.stream.seek(0)
            image = Image.open(file.stream)

            output = BytesIO()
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
                        continue
            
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
    port = int(os.getenv("PORT", "5555"))
    print(f"Servidor iniciado en: http://127.0.0.1:{port}")
    app.run(host=host, port=port, debug=False)
