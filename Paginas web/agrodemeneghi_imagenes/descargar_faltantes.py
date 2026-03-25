"""
descargar_faltantes.py
Descarga imágenes para los 89 productos sin imagen en tienda.html,
usando términos de búsqueda simplificados, y actualiza tienda.html.
"""
import re, json, sys, time, shutil, pathlib, requests
sys.stdout.reconfigure(encoding='utf-8')
from ddgs import DDGS

TIENDA_HTML = pathlib.Path(r"C:\Paginas web\tienda.html")
IMGS_DST    = pathlib.Path(r"C:\Paginas web\imagenes_productos")
DELAY       = 2.2
TIMEOUT     = 15

# ─── Sufijos de búsqueda por grupo ────────────────────────────────────────
SUFIJO = {
    "NUTRICION"   : "fertilizer nutrient agricultural bottle product",
    "FUNGICIDA"   : "fungicide agricultural bottle product",
    "HERBICIDA"   : "herbicide agricultural bottle product",
    "INSECTICIDA" : "insecticide agricultural bottle product",
    "BACTERICIDA" : "bactericide copper agricultural product",
    "COADYUVANTE" : "agricultural adjuvant surfactant bottle",
    "GAS ETILENO" : "agricultural product",
    "EQUIPO"      : "agricultural sprayer equipment",
}

# ─── Overrides manuales para nombres especiales ───────────────────────────
OVERRIDE_QUERY = {
    "PAQUETE CAÑOTAS 2 HA 2 X 1"             : "sugarcane fertilizer package agricultural",
    "NEGRO ACOLCHADO PIÑA 35 G G 11.80X300"  : "black plastic mulch film agricultural",
    "RAFIA TWINE 1050 4 KG -"                : "agricultural baling twine polypropylene",
    "IXI (PARAQUAT)"                         : "paraquat herbicide bottle agricultural",
    "ASPERSORA MOTORIZADA AGRICOLA 4T/25L"   : "motorized agricultural backpack sprayer 4 stroke 25L",
    "ASPERSORA GLORIA"                       : "Gloria agricultural sprayer pump",
    "ASPERSORA SWISSMEX"                     : "Swissmex agricultural sprayer",
    "ASPERSORA 425"                          : "backpack agricultural sprayer pump 20L",
    "BOMBA AGRICOLA DE PRECISION KAPPA 43 C1": "Kappa precision agricultural pump sprayer",
    "BIOARRANKE 8-24    5 LITROS"            : "Bioarranque 8-24 liquid fertilizer starter",
    "BIOARRANKE 8-24   PZA 20 LTS"          : "Bioarranque 8-24 liquid fertilizer 20L",
    "BIOARRANQUE 8-24"                       : "Bioarranque 8-24 liquid fertilizer root",
    "BIOARRANQUE 8-25"                       : "Bioarranque liquid fertilizer root starter",
    "BIOARRANQUE 8-26"                       : "Bioarranque liquid fertilizer root starter",
    "KAXTOLI (Sulfato Kanamicina) 16 x"     : "kanamycin sulfate bactericide agricultural",
    "CONVEY COMBINADO (KIT 0.1 + 1L)"       : "Convey herbicide agricultural kit",
    "ALIEN 60% GD 250x10 G"                 : "Alien atrazine herbicide granule agricultural",
    "AMETREX 80 WG 1 KG (IEPS 0%) a"       : "Ametrex ametryn herbicide WG agricultural",
    "CAYAANA 41% LS 2x10 L"                 : "glyphosate herbicide 41% agricultural bottle",
    "ORUS 101 26% SC 2x10 L"               : "Orus herbicide SC agricultural bottle",
    "ORUS MAX 96% GD"                       : "Orus Max herbicide granule agricultural",
    "RAYOQUAT 25% SC"                       : "paraquat herbicide SC agricultural bottle",
    "UNIAMINA 480"                          : "amine 480 herbicide agricultural bottle",
    "ASPID MAX 300"                         : "Aspid insecticide agricultural bottle",
    "BOTMIDY 24 x"                          : "Botmidy imidacloprid insecticide agricultural",
    "BOTMIDY 24X500ML"                      : "imidacloprid insecticide agricultural bottle 500ml",
    "SEMEVIN FS350 20 X"                    : "Semevin thiamethoxam seed treatment insecticide",
    "STINGUO 70 64 x"                       : "Stinguo imidacloprid insecticide agricultural",
    "KIK 100 CE 64 X"                       : "Kik cypermethrin insecticide agricultural",
    "DIAZOL 600 EW 2 X"                     : "diazinon 600 insecticide agricultural bottle",
    "CHLORBAN 400 CE"                       : "chlorpyrifos 400 insecticide agricultural bottle",
    "BAVARON 1.80% CE"                      : "Bavaron tau fluvalinate insecticide agricultural",
    "BIONEX"                                : "Bionex adjuvant surfactant agricultural bottle",
    "HUMIPLEX 50 G ESFERICO"               : "humic acid granule soil amendment agricultural",
    "NANOPRO"                               : "nanopro adjuvant surfactant agricultural bottle",
    "MYCOUP ACTIV BIOLOG 10 X 1 K"         : "mycorrhizae biostimulant agricultural powder",
    "PROGIBB 40% GS 250 GRS"              : "ProGibb gibberellic acid 40% agricultural",
    "RETAIN 830GRS"                        : "Retain AVG aminoethoxyvinylglycine plant growth regulator",
    "LPG456"                               : "NPK liquid fertilizer agricultural bottle",
    "STYRON"                               : "Styron agricultural nutrient bottle",
}

def nombre_base(s):
    """Limpia el nombre del producto dejando solo el nombre comercial."""
    s = re.sub(r'\(.*?\)', '', s)                                        # quita paréntesis
    s = re.sub(r'\s+\d+\s*[xX]\s*[\d.,]+\s*(ML|L|KG?|G|GRS?|LT|CC|K)?\b.*', '', s, flags=re.I)  # quita presentación
    s = re.sub(r'\s+(WP|SC|CE|EC|FS|SL|EW|GD|WG|LS|FC|CS|SL)\d*\s*$', '', s, flags=re.I)        # quita código técnico final
    s = re.sub(r'\s+\d+\s*$', '', s)                                     # quita número final suelto
    return s.strip()

def buscar_ddgs(query):
    try:
        res = list(DDGS().images(query, max_results=8))
        for r in res:
            url = r.get("image", "")
            if url and url.startswith("http"):
                return url
    except Exception as e:
        pass
    return None

def descargar(url, destino):
    headers = {"User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    )}
    try:
        r = requests.get(url, headers=headers, timeout=TIMEOUT, stream=True)
        r.raise_for_status()
        if "image" not in r.headers.get("Content-Type", ""):
            return False
        with open(destino, "wb") as f:
            for chunk in r.iter_content(8192):
                f.write(chunk)
        if destino.stat().st_size < 3000:
            destino.unlink()
            return False
        return True
    except:
        if destino.exists(): destino.unlink()
        return False

# ─── 1. Cargar tienda.html y encontrar productos sin imagen ───────────────
html = TIENDA_HTML.read_text(encoding="utf-8")
m    = re.search(r'const PRODUCTOS\s*=\s*(\[.*?\]);', html, re.DOTALL)
productos = json.loads(m.group(1))
sin_img   = [p for p in productos if not p.get("img")]
print(f"Productos sin imagen: {len(sin_img)}\n")

# ─── 2. Descargar imágenes ────────────────────────────────────────────────
IMGS_DST.mkdir(exist_ok=True)
descargados = 0
errores = []

for i, p in enumerate(sin_img, 1):
    nombre_full = p["nombreFull"]
    grupo       = p.get("grupo", "").upper()
    id_prod     = p["id"]
    archivo     = f"extra_{id_prod:03d}.jpg"
    destino     = IMGS_DST / archivo

    # Ya descargada
    if destino.exists() and destino.stat().st_size > 3000:
        p["img"] = f"imagenes_productos/{archivo}"
        descargados += 1
        print(f"[{i:2d}/{len(sin_img)}] EXISTE   {nombre_full}")
        continue

    # Determinar query
    if nombre_full in OVERRIDE_QUERY:
        query = OVERRIDE_QUERY[nombre_full]
    else:
        base  = nombre_base(nombre_full)
        sufijo = SUFIJO.get(grupo, "agricultural product bottle")
        query = f"{base} {sufijo}"

    print(f"[{i:2d}/{len(sin_img)}] Buscando: {query[:70]}")

    url = buscar_ddgs(query)
    time.sleep(DELAY)

    if url and descargar(url, destino):
        p["img"] = f"imagenes_productos/{archivo}"
        descargados += 1
        print(f"           OK  → {archivo}  ({destino.stat().st_size:,} bytes)")
    else:
        # Intento 2: solo nombre base sin sufijo
        base2 = nombre_base(nombre_full)
        if base2 != query:
            url2 = buscar_ddgs(base2 + " agricultural")
            time.sleep(DELAY)
            if url2 and descargar(url2, destino):
                p["img"] = f"imagenes_productos/{archivo}"
                descargados += 1
                print(f"           OK2 → {archivo}")
                continue
        errores.append(nombre_full)
        print(f"           FALLO")

print(f"\nDescargados: {descargados} / {len(sin_img)}")
if errores:
    print(f"Sin imagen ({len(errores)}):")
    for e in errores: print(f"  - {e}")

# ─── 3. Reconstruir PRODUCTOS en el HTML ──────────────────────────────────
# Merge: actualizar productos que tenían img + los recién asignados
mapa_nuevo = {p["id"]: p for p in sin_img}
for p in productos:
    if p["id"] in mapa_nuevo:
        p["img"] = mapa_nuevo[p["id"]].get("img", p.get("img", ""))

lineas    = [json.dumps(p, ensure_ascii=False, separators=(",", ":")) for p in productos]
nuevo_json = "[\n" + ",\n".join(lineas) + "\n]"
html_nuevo = html[:m.start(1)] + nuevo_json + html[m.end(1):]

# ─── 4. Mejorar CSS de imagen: object-fit cover para que rellene ──────────
# Cambiar la línea del <img> en renderCard
html_nuevo = html_nuevo.replace(
    'style="width:100%;height:100%;object-fit:contain;padding:8px;"',
    'style="width:100%;height:100%;object-fit:cover;"'
)

# También mejorar el estilo CSS de .prod-img para fondo blanco cuando hay imagen
old_css = ".prod-img{height:130px;display:flex;align-items:center;justify-content:center;position:relative;overflow:hidden;}"
new_css = ".prod-img{height:145px;display:flex;align-items:center;justify-content:center;position:relative;overflow:hidden;background:#fff;}"
html_nuevo = html_nuevo.replace(old_css, new_css)

# ─── 5. Guardar ───────────────────────────────────────────────────────────
shutil.copy2(TIENDA_HTML, TIENDA_HTML.with_suffix(".html.bak2"))
TIENDA_HTML.write_text(html_nuevo, encoding="utf-8")
print(f"\ntienda.html actualizado.")
total_con_img = sum(1 for p in productos if p.get("img"))
print(f"Total con imagen: {total_con_img} / {len(productos)}")
