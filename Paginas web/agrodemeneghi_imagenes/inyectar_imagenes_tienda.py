"""
inyectar_imagenes_tienda.py
Mapea las imágenes descargadas a los productos de tienda.html y actualiza el HTML.

Estrategia de matching (pres[0] de tienda → PRODUCTO en Excel):
  1. Coincidencia exacta (case-insensitive)
  2. Coincidencia parcial: si el nombre del producto de tienda está contenido en PRODUCTO del Excel

Resultado: añade campo `img` a cada objeto del array PRODUCTOS en tienda.html
y actualiza renderCard para mostrar la imagen real.
"""

import re
import json
import shutil
import pathlib
import openpyxl

# ── Rutas ──────────────────────────────────────────────────────────────────
EXCEL_PATH  = pathlib.Path(r"C:\Paginas web\agrodemeneghi_imagenes\CLASIFICACION_AGRODEMENEGHI_CON_PROMPTS.xlsx")
TIENDA_HTML = pathlib.Path(r"C:\Paginas web\tienda.html")
IMGS_SRC    = pathlib.Path(r"C:\Paginas web\agrodemeneghi_imagenes\imagenes_agrodemeneghi")
IMGS_DST    = pathlib.Path(r"C:\Paginas web\imagenes_productos")   # destino junto al HTML
SHEET       = "PROMPTS IMAGEN"

# ── 1. Copiar imágenes junto al HTML ───────────────────────────────────────
print("Copiando imágenes a C:\\Paginas web\\imagenes_productos\\...")
IMGS_DST.mkdir(parents=True, exist_ok=True)
copiadas = 0
for img in IMGS_SRC.glob("*.jpg"):
    dst = IMGS_DST / img.name
    if not dst.exists():
        shutil.copy2(img, dst)
        copiadas += 1
print(f"  {copiadas} imágenes copiadas ({len(list(IMGS_DST.glob('*.jpg')))} totales en destino)")

# ── 2. Construir mapa PRODUCTO_UPPER → nombre_archivo ─────────────────────
wb = openpyxl.load_workbook(EXCEL_PATH)
ws = wb[SHEET]
cols = {cell.value: cell.column - 1 for cell in ws[1] if cell.value}

# { "ACIGGIB 10% REACT MAX 12 X 1 L": "001_ACIGGIB_10_React_Max_12_X_1_L.jpg", ... }
mapa_producto = {}
for row in ws.iter_rows(min_row=2, values_only=True):
    if not row[0]:
        continue
    prod  = str(row[cols["PRODUCTO"]]       or "").strip()
    arch  = str(row[cols["NOMBRE ARCHIVO"]] or "").strip()
    if prod and arch:
        mapa_producto[prod.upper()] = arch

print(f"  {len(mapa_producto)} productos en Excel")

# ── 3. Leer tienda.html ───────────────────────────────────────────────────
html = TIENDA_HTML.read_text(encoding="utf-8")

# Extraer el bloque const PRODUCTOS = [ ... ];
match = re.search(r'const PRODUCTOS\s*=\s*(\[.*?\]);', html, re.DOTALL)
if not match:
    raise ValueError("No se encontró const PRODUCTOS en tienda.html")

productos_json = match.group(1)
productos = json.loads(productos_json)
print(f"  {len(productos)} productos en tienda.html")

# ── 4. Asignar imagen a cada producto ─────────────────────────────────────
asignados   = 0
sin_imagen  = 0
no_existe   = 0

for p in productos:
    presentaciones = p.get("pres", [])
    img_file = None

    # Buscar por cada presentación (primero exacto, luego parcial)
    for pres in presentaciones:
        key = pres.strip().upper()
        if key in mapa_producto:
            candidato = mapa_producto[key]
            if (IMGS_DST / candidato).exists():
                img_file = candidato
                break

    # Si no encontró por presentación, buscar por nombreFull
    if not img_file:
        nombre_full = p.get("nombreFull", "").strip().upper()
        for prod_key, arch in mapa_producto.items():
            if prod_key.startswith(nombre_full):
                if (IMGS_DST / arch).exists():
                    img_file = arch
                    break

    if img_file:
        p["img"] = f"imagenes_productos/{img_file}"
        asignados += 1
    else:
        # Verificar si la imagen existe aunque no esté en el mapa
        no_existe += 1
        sin_imagen += 1

print(f"  ✓ Con imagen   : {asignados}")
print(f"  ✗ Sin imagen   : {sin_imagen}")

# ── 5. Reconstruir JSON compacto (una línea por producto) ─────────────────
lineas = []
for p in productos:
    lineas.append(json.dumps(p, ensure_ascii=False, separators=(',', ':')))
nuevo_json = "[\n" + ",\n".join(lineas) + "\n]"

# ── 6. Reemplazar bloque PRODUCTOS en el HTML ─────────────────────────────
html_nuevo = html[:match.start(1)] + nuevo_json + html[match.end(1):]

# ── 7. Actualizar renderCard para mostrar imagen cuando existe ─────────────
# Reemplaza el bloque prod-img para mostrar <img> si p.img existe
viejo_render = (
    "+'<div class=\"prod-img\" style=\"background:linear-gradient(135deg,'+cat.bg+' 0%,'+cat.color+'33 100%)\">'\\n"
    "    +'<div class=\"prod-img-icon\" style=\"color:'+cat.color+'\">'+icon+'</div>'\\n"
    "    +'<div class=\"prod-img-letter\" style=\"color:'+cat.color+'\">'+cat.icon+'</div>'\\n"
    "    +'</div>'"
)

nuevo_render = (
    "+'<div class=\"prod-img\" style=\"background:linear-gradient(135deg,'+cat.bg+' 0%,'+cat.color+'33 100%)\">'\\n"
    "    +(p.img"
    "      ?'<img src=\"'+p.img+'\" alt=\"'+p.nombre+'\" style=\"width:100%;height:100%;object-fit:contain;padding:8px;\">'"
    "      :'<div class=\"prod-img-icon\" style=\"color:'+cat.color+'\">'+icon+'</div>'"
    "       +'<div class=\"prod-img-letter\" style=\"color:'+cat.color+'\">'+cat.icon+'</div>')\\n"
    "    +'</div>'"
)

# Búsqueda más robusta: buscar el patrón exacto en el HTML
patron_render = (
    r"'\<div class=\"prod-img\" style=\"background:linear-gradient\(135deg,'\+cat\.bg\+' 0%,'\+cat\.color\+'33 100%\)\">'\\s*"
    r"\+'<div class=\"prod-img-icon\" style=\"color:'\+cat\.color\+'\">'\+icon\+'</div>'\\s*"
    r"\+'<div class=\"prod-img-letter\" style=\"color:'\+cat\.color\+'\">'\+cat\.icon\+'</div>'\\s*"
    r"\+'</div>'"
)

# Usar reemplazo literal en el texto
bloque_viejo = (
    "'<div class=\"prod-img\" style=\"background:linear-gradient(135deg,'+cat.bg+' 0%,'+cat.color+'33 100%)\">'\n"
    "    +'<div class=\"prod-img-icon\" style=\"color:'+cat.color+'\">'+icon+'</div>'\n"
    "    +'<div class=\"prod-img-letter\" style=\"color:'+cat.color+'\">'+cat.icon+'</div>'\n"
    "    +'</div>'"
)

bloque_nuevo = (
    "'<div class=\"prod-img\" style=\"background:linear-gradient(135deg,'+cat.bg+' 0%,'+cat.color+'33 100%)\">'\n"
    "    +(p.img\n"
    "      ?'<img src=\"'+p.img+'\" alt=\"'+p.nombre+'\" style=\"width:100%;height:100%;object-fit:contain;padding:8px;\">'\n"
    "      :'<div class=\"prod-img-icon\" style=\"color:'+cat.color+'\">'+icon+'</div>'\n"
    "       +'<div class=\"prod-img-letter\" style=\"color:'+cat.color+'\">'+cat.icon+'</div>')\n"
    "    +'</div>'"
)

if bloque_viejo in html_nuevo:
    html_nuevo = html_nuevo.replace(bloque_viejo, bloque_nuevo, 1)
    print("  ✓ renderCard actualizado para mostrar imágenes")
else:
    print("  ⚠ No se pudo parchear renderCard automáticamente — revisa manualmente")
    print("    Busca en tienda.html el bloque prod-img-icon y añade la condición p.img")

# ── 8. Guardar (backup primero) ───────────────────────────────────────────
backup = TIENDA_HTML.with_suffix(".html.bak")
shutil.copy2(TIENDA_HTML, backup)
print(f"  Backup guardado: {backup}")

TIENDA_HTML.write_text(html_nuevo, encoding="utf-8")
print(f"  ✓ tienda.html actualizado")
print("\nListo. Abre tienda.html en el navegador para verificar.")
