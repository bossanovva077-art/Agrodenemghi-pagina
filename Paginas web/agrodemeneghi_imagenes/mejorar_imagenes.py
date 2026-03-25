"""
mejorar_imagenes.py
Para cada imagen de producto:
  1. Elimina el fondo con IA (rembg)
  2. Pega el producto sobre fondo blanco
  3. Aplica nitidez y contraste
  4. Guarda en la misma carpeta (sobreescribe)
"""
import sys, pathlib, shutil
sys.stdout.reconfigure(encoding='utf-8')
from PIL import Image, ImageEnhance, ImageFilter, ImageOps
from rembg import remove, new_session
import io

IMGS_DIR = pathlib.Path(r"C:\Paginas web\imagenes_productos")
BACKUP   = pathlib.Path(r"C:\Paginas web\imagenes_productos_original")
TARGET_W = 600   # ancho destino
TARGET_H = 600   # alto destino
PADDING  = 40    # píxeles de margen alrededor del producto

# ── 1. Backup ──────────────────────────────────────────────────────────────
if not BACKUP.exists():
    print("Creando backup de imagenes originales...")
    shutil.copytree(IMGS_DIR, BACKUP)
    print(f"  Backup en: {BACKUP}")
else:
    print("Backup ya existe, saltando.")

# ── 2. Iniciar sesión rembg (descarga modelo la primera vez ~170MB) ────────
print("\nCargando modelo de IA para eliminar fondos...")
session = new_session("u2net")
print("  Modelo listo.")

imgs = sorted(IMGS_DIR.glob("*.jpg"))
print(f"\nProcesando {len(imgs)} imagenes...\n")

ok = err = 0
for i, img_path in enumerate(imgs, 1):
    try:
        # Leer original
        src = Image.open(img_path).convert("RGBA")

        # ── Eliminar fondo ──
        img_bytes = io.BytesIO()
        src.save(img_bytes, format="PNG")
        result_bytes = remove(img_bytes.getvalue(), session=session)
        fg = Image.open(io.BytesIO(result_bytes)).convert("RGBA")

        # ── Recortar espacio vacío ──
        bbox = fg.getbbox()
        if bbox:
            fg = fg.crop(bbox)

        # ── Centrar con padding en lienzo cuadrado blanco ──
        canvas = Image.new("RGBA", (TARGET_W, TARGET_H), (255, 255, 255, 255))
        fw, fh = fg.size
        scale  = min((TARGET_W - PADDING*2) / fw, (TARGET_H - PADDING*2) / fh)
        nw, nh = int(fw * scale), int(fh * scale)
        fg_resized = fg.resize((nw, nh), Image.LANCZOS)
        x = (TARGET_W - nw) // 2
        y = (TARGET_H - nh) // 2
        canvas.paste(fg_resized, (x, y), fg_resized)

        # ── Convertir a RGB ──
        final = canvas.convert("RGB")

        # ── Nitidez y contraste ──
        final = ImageEnhance.Sharpness(final).enhance(1.6)
        final = ImageEnhance.Contrast(final).enhance(1.15)
        final = ImageEnhance.Brightness(final).enhance(1.05)

        # ── Guardar como JPG alta calidad ──
        final.save(img_path, format="JPEG", quality=90, optimize=True)

        ok += 1
        print(f"[{i:3d}/{len(imgs)}] OK  {img_path.name}")

    except Exception as e:
        err += 1
        print(f"[{i:3d}/{len(imgs)}] ERR {img_path.name}: {e}")

print(f"\nListo. OK: {ok}  Errores: {err}")
print("Las imagenes originales estan en:", BACKUP)
