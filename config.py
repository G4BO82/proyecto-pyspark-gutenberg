"""Rutas compartidas por toda la aplicación."""
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATOS = BASE / "datos"
LIBROS_DIR = DATOS / "libros"            # archivos .txt descargados
CATALOGO = DATOS / "libros.json"         # [{"id": "84", "titulo": "...", "archivo": "84.txt"}]
PESOS = DATOS / "pesos.parquet"          # libro, palabra, peso (TF-IDF)
SIMILITUDES = DATOS / "similitudes.parquet"  # matriz libro x libro (coseno)

LIBROS_DIR.mkdir(parents=True, exist_ok=True)
