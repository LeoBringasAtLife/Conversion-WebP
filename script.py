from pathlib import Path
from PIL import Image, UnidentifiedImageError

# Límite de seguridad
Image.MAX_IMAGE_PIXELS = 100_000_000

BASE = Path(__file__).parent
ENTRADA = BASE / "entrada"
SALIDA = BASE / "salida_webp"

# Formatos unificados con la aplicación web
FORMATOS = {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff", ".gif", ".webp"}

# Calidad por defecto para el script
CALIDAD = 85

ENTRADA.mkdir(exist_ok=True)
SALIDA.mkdir(exist_ok=True)

archivos = [p for p in ENTRADA.iterdir() if p.is_file() and p.suffix.lower() in FORMATOS]

if not archivos:
    print(f"No hay imágenes en: {ENTRADA}")
else:
    for ruta in archivos:
        destino = SALIDA / f"{ruta.stem}.webp"
        try:
            with Image.open(ruta) as img:
                img.verify()
            
            # Reabrimos para convertir (verify() cierra la instancia segura)
            with Image.open(ruta) as img:
                # Conserva transparencia (si la hay) y limpia metadatos EXIF
                img.save(destino, "WEBP", quality=CALIDAD, method=6, exif=b"")
            print(f"Convertido: {ruta.name} → {destino.name}")
            
        except UnidentifiedImageError:
            print(f"Saltado (no es imagen válida o segura): {ruta.name}")
        except Image.DecompressionBombError:
            print(f"Saltado (Demasiado grande / Decompression Bomb): {ruta.name}")
        except Exception as e:
            print(f"¡Error con {ruta.name}: {e}!")

print("Proceso finalizado.")
