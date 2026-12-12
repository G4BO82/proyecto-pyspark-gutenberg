"""Paso 1: descarga de los libros más descargados de Gutenberg (solo requests + BeautifulSoup)."""
import json
import re
import shutil
import time

import requests
from bs4 import BeautifulSoup

from config import CATALOGO, LIBROS_DIR, PESOS, SIMILITUDES

URL_TOP = "https://www.gutenberg.org/browse/scores/top"
URL_TXT = "https://www.gutenberg.org/ebooks/{id}.txt.utf-8"
HEADERS = {"User-Agent": "Mozilla/5.0 (proyecto academico PySpark)"}


def obtener_top100():
    """Devuelve [(id, titulo)] del 'Top 100 EBooks yesterday'."""
    resp = requests.get(URL_TOP, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    encabezado = soup.find("h2", id="books-last1")
    lista = encabezado.find_next("ol") if encabezado else soup.find("ol")
    libros = []
    for a in lista.find_all("a", href=True):
        m = re.fullmatch(r"/ebooks/(\d+)", a["href"])
        if m:
            # El texto termina con el número de descargas: "Título by Autor (12345)"
            titulo = re.sub(r"\s*\(\d+\)\s*$", "", a.get_text(" ", strip=True))
            libros.append((m.group(1), titulo))
    return libros


def descargar_libros(n):
    """Descarga los primeros n libros en formato txt. Reemplaza la descarga anterior."""
    top = obtener_top100()
    if not top:
        raise RuntimeError("No se pudo leer la lista de Gutenberg.")

    # Descarga nueva = carpeta limpia y resultados anteriores invalidados
    shutil.rmtree(LIBROS_DIR, ignore_errors=True)
    LIBROS_DIR.mkdir(parents=True, exist_ok=True)
    for ruta in (CATALOGO, PESOS, SIMILITUDES):
        ruta.unlink(missing_ok=True)

    catalogo, omitidos = [], []
    for id_, titulo in top:
        if len(catalogo) == n:
            break
        try:
            r = requests.get(URL_TXT.format(id=id_), headers=HEADERS, timeout=60)
            if r.status_code != 200 or not r.content:
                raise ValueError(f"HTTP {r.status_code}")
        except Exception:
            omitidos.append(titulo)   # libro sin txt: se pasa al siguiente de la lista
            continue
        archivo = f"{id_}.txt"
        (LIBROS_DIR / archivo).write_bytes(r.content)
        catalogo.append({"id": id_, "titulo": titulo, "archivo": archivo})
        time.sleep(1)  # cortesía con el servidor

    CATALOGO.write_text(json.dumps(catalogo, ensure_ascii=False, indent=2), encoding="utf-8")
    return catalogo, omitidos
