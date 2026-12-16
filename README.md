# Proyecto PySpark – Libros de Gutenberg Grupo 5-3

## Requisitos
- Python 3.9+
- **Java 8, 11 o 17** (lo necesita PySpark). Verifica con `java -version`.

## Ejecutar
```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
Abre http://127.0.0.1:5000 y usa los botones en orden: 1 → 2 → 3 y 4.

## Estructura
- `app.py` – servidor Flask y rutas.
- `descargar.py` – paso 1 (requests + BeautifulSoup, sin Spark).
- `procesamiento.py` – paso 2 (PySpark: TF-IDF + similitud coseno) y pasos 3 y 4 (leen de disco).
- `datos/` – se crea solo: libros .txt, `pesos.parquet` y `similitudes.parquet`.

## Cómo se calcula
1. Minúsculas → se eliminan `string.punctuation` → se eliminan stopwords en inglés de `nltk`.
2. Peso de cada palabra en cada libro: `tf * ln(N / df)` (TF-IDF).
3. Matriz de similitudes: similitud coseno entre los vectores de pesos de cada par de libros.
