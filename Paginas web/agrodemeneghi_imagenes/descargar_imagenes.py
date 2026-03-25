"""
descargar_imagenes.py
Lee CLASIFICACION_AGRODEMENEGHI_CON_PROMPTS.xlsx (hoja: PROMPTS IMAGEN),
busca imágenes de cada producto en internet y las descarga.

Estrategia de búsqueda (3 intentos en orden):
  1. Nombre exacto del producto + términos agrícolas (EN)
  2. Nombre simplificado del producto (sin presentación/volumen)
  3. Fallback genérico por GRUPO (fungicida, herbicida, etc.)

Requiere:  pip install ddgs openpyxl requests tqdm
Opcional:  pip install google-search-results  (SerpAPI, requiere API key de pago)
"""

import os
import re
import time
import logging
import pathlib
import requests
import openpyxl
from tqdm import tqdm
from ddgs import DDGS

# ─── CONFIGURACIÓN ───────────────────────────────────────────────────────────
EXCEL_PATH  = pathlib.Path(r"C:\Paginas web\agrodemeneghi_imagenes\CLASIFICACION_AGRODEMENEGHI_CON_PROMPTS.xlsx")
SHEET_NAME  = "PROMPTS IMAGEN"
OUTPUT_DIR  = EXCEL_PATH.parent / "imagenes_agrodemeneghi"
LOG_FILE    = EXCEL_PATH.parent / "descarga_log.txt"

# SerpAPI (opcional). Pon tu key y cambia USE_SERPAPI = True
USE_SERPAPI = False
SERPAPI_KEY = "TU_API_KEY_AQUI"

# Pausa entre peticiones (evita bloqueo por rate-limit)
DELAY_BUSQUEDA = 2.0
DELAY_DESCARGA = 0.5
TIMEOUT        = 15

# Términos en inglés para DuckDuckGo (mejores resultados)
GRUPO_EN = {
    "FUNGICIDA"   : "fungicide agrochemical bottle product",
    "HERBICIDA"   : "herbicide agrochemical bottle product",
    "INSECTICIDA" : "insecticide agrochemical bottle product",
    "NUTRICION"   : "liquid fertilizer foliar agrochemical bottle",
    "BACTERICIDA" : "bactericide agrochemical bottle product",
    "COADYUVANTE" : "agricultural adjuvant surfactant bottle",
    "EQUIPO"      : "agricultural sprayer GPS precision farming equipment",
    "GAS ETILENO" : "ethylene gas cylinder agricultural ripening",
}
FALLBACK_DEFAULT = "agrochemical pesticide bottle product"
# ─────────────────────────────────────────────────────────────────────────────

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-7s  %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
log = logging.getLogger(__name__)


def simplificar(nombre: str) -> str:
    """Elimina la presentación (ej. '12 X 1 L') del nombre del producto."""
    s = re.sub(r'\s+\d+\s*[xX]\s*[\d.]+\s*(ML|L|KG|G|LT|CC)?.*', '', nombre, flags=re.IGNORECASE)
    s = re.sub(r'\(.*?\)', '', s)
    return s.strip()


def ddgs_image(query: str) -> str | None:
    """Busca una imagen con DuckDuckGo. Devuelve la primera URL válida o None."""
    try:
        resultados = list(DDGS().images(query, max_results=6))
        for r in resultados:
            url = r.get("image", "")
            if url and url.startswith("http"):
                return url
    except Exception as e:
        log.debug(f"DDGS '{query}': {e}")
    return None


def serpapi_image(query: str) -> str | None:
    """Busca imagen con SerpAPI Google Images (requiere API key)."""
    try:
        from serpapi import GoogleSearch
        res = GoogleSearch({"engine": "google_images", "q": query,
                            "api_key": SERPAPI_KEY, "num": 5}).get_dict()
        for r in res.get("images_results", []):
            url = r.get("original", "")
            if url and url.startswith("http"):
                return url
    except Exception as e:
        log.debug(f"SerpAPI '{query}': {e}")
    return None


def buscar_url(query: str) -> str | None:
    url = serpapi_image(query) if USE_SERPAPI else None
    return url or ddgs_image(query)


def descargar(url: str, destino: pathlib.Path) -> bool:
    """Descarga la imagen y la guarda. Devuelve True si éxito."""
    headers = {"User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    )}
    try:
        r = requests.get(url, headers=headers, timeout=TIMEOUT, stream=True)
        r.raise_for_status()
        ct = r.headers.get("Content-Type", "")
        if "image" not in ct and "octet-stream" not in ct:
            return False
        with open(destino, "wb") as f:
            for chunk in r.iter_content(8192):
                f.write(chunk)
        if destino.stat().st_size < 2000:
            destino.unlink()
            return False
        return True
    except Exception as e:
        log.debug(f"Descarga {url}: {e}")
        if destino.exists():
            destino.unlink()
        return False


def procesar(producto: str, grupo: str, nombre_archivo: str) -> str:
    destino = OUTPUT_DIR / nombre_archivo

    if destino.exists() and destino.stat().st_size > 2000:
        return "ya_existe"

    simple = simplificar(producto)
    grupo_up = grupo.upper()

    # Intento 1 — nombre exacto del producto
    url = buscar_url(f"{producto} agrochemical product bottle")
    time.sleep(DELAY_BUSQUEDA)
    if url and descargar(url, destino):
        return "ok_exacto"

    # Intento 2 — nombre simplificado (sin presentación)
    if simple != producto:
        url = buscar_url(f"{simple} agrochemical agricultural product")
        time.sleep(DELAY_BUSQUEDA)
        if url and descargar(url, destino):
            return "ok_simple"

    # Intento 3 — fallback por GRUPO
    query_grupo = GRUPO_EN.get(grupo_up, FALLBACK_DEFAULT)
    url = buscar_url(query_grupo)
    time.sleep(DELAY_BUSQUEDA)
    if url and descargar(url, destino):
        return "fallback_grupo"

    return "error"


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    log.info(f"Salida → {OUTPUT_DIR}")

    wb = openpyxl.load_workbook(EXCEL_PATH)
    ws = wb[SHEET_NAME]

    # Mapear columnas por nombre de encabezado
    cols = {cell.value: cell.column - 1 for cell in ws[1] if cell.value}
    ci_prod  = cols.get("PRODUCTO")
    ci_grupo = cols.get("GRUPO")
    ci_arch  = cols.get("NOMBRE ARCHIVO")

    if None in (ci_prod, ci_grupo, ci_arch):
        log.error(f"Columnas no encontradas. Disponibles: {list(cols.keys())}")
        return

    filas = [r for r in ws.iter_rows(min_row=2, values_only=True) if r[0] is not None]
    log.info(f"Productos a procesar: {len(filas)}")

    stats = {"ya_existe": 0, "ok_exacto": 0, "ok_simple": 0, "fallback_grupo": 0, "error": 0}
    iconos = {"ya_existe": "⏭", "ok_exacto": "✓", "ok_simple": "✓~", "fallback_grupo": "↩", "error": "✗"}

    for fila in tqdm(filas, desc="Imágenes", unit="img"):
        producto = str(fila[ci_prod]  or "").strip()
        grupo    = str(fila[ci_grupo] or "").strip()
        archivo  = str(fila[ci_arch]  or "").strip()

        if not producto or not archivo:
            continue

        estado = procesar(producto, grupo, archivo)
        stats[estado] = stats.get(estado, 0) + 1
        log.info(f"{iconos.get(estado,'?')}  [{estado:14s}]  {archivo}  ←  {producto[:55]}")
        time.sleep(DELAY_DESCARGA)

    log.info("─" * 65)
    log.info("RESUMEN:")
    for k, v in stats.items():
        log.info(f"  {k:14s}: {v}")
    log.info(f"  TOTAL         : {sum(stats.values())}")
    log.info(f"Log → {LOG_FILE}")


if __name__ == "__main__":
    main()
