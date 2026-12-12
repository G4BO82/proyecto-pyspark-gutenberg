"""Pasos 2-4: cálculo con PySpark (TF-IDF + similitud coseno) y consultas sobre lo guardado en disco."""
import json
import os
import string
import sys
from collections import Counter

import pandas as pd

from config import CATALOGO, LIBROS_DIR, PESOS, SIMILITUDES

# string.punctuation no incluye comillas/guiones tipográficos, muy comunes en Gutenberg.
# Si tu profesor exige SOLO string.punctuation, deja esto como cadena vacía.
EXTRA_PUNTUACION = "“”‘’—–…"


def leer_catalogo():
    if not CATALOGO.exists():
        return []
    return json.loads(CATALOGO.read_text(encoding="utf-8"))


def titulos():
    return {l["id"]: l["titulo"] for l in leer_catalogo()}


# --------------------------------------------------------------------------- #
# Paso 2: vectores de pesos y matriz de similitudes (PySpark)
# --------------------------------------------------------------------------- #
def calcular_similitudes():
    import nltk
    from nltk.corpus import stopwords
    from pyspark.sql import SparkSession
    from pyspark.sql import functions as F

    libros = leer_catalogo()
    if len(libros) < 2:
        raise ValueError("Descarga al menos 2 libros antes de calcular.")

    nltk.download("stopwords", quiet=True)
    sw = set(stopwords.words("english"))
    tabla = str.maketrans("", "", string.punctuation + EXTRA_PUNTUACION)
    items = [(l["id"], str(LIBROS_DIR / l["archivo"])) for l in libros]

    def contar_palabras(item):
        """Se ejecuta en los workers: lee un libro y devuelve (libro, palabra, frecuencia)."""
        id_, ruta = item
        with open(ruta, encoding="utf-8", errors="ignore") as f:
            texto = f.read()
        # Quitar la licencia/encabezado de Gutenberg para no sesgar los pesos
        ini = texto.find("*** START OF")
        if ini != -1:
            texto = texto[texto.find("\n", ini) + 1:]
        fin = texto.rfind("*** END OF")
        if fin != -1:
            texto = texto[:fin]
        palabras = [p for p in texto.lower().translate(tabla).split() if p not in sw]
        return [(id_, p, c) for p, c in Counter(palabras).items()]

    os.environ["PYSPARK_PYTHON"] = sys.executable
    spark = (SparkSession.builder.master("local[*]").appName("similitud_libros")
             .config("spark.ui.enabled", "false")
             .config("spark.sql.shuffle.partitions", "16").getOrCreate())
    try:
        N = len(items)
        filas = spark.sparkContext.parallelize(items, N).flatMap(contar_palabras)
        tf = spark.createDataFrame(filas, "libro string, palabra string, tf long")

        # TF-IDF: peso = tf * ln(N / df)
        df = tf.groupBy("palabra").agg(F.count("libro").alias("df"))
        pesos = (tf.join(df, "palabra")
                   .withColumn("peso", F.col("tf") * F.log(F.lit(float(N)) / F.col("df")))
                   .filter("peso > 0")
                   .select("libro", "palabra", "peso").cache())

        normas = pesos.groupBy("libro").agg(F.sqrt(F.sum(F.col("peso") ** 2)).alias("norma"))
        n1 = normas.select(F.col("libro").alias("l1"), F.col("norma").alias("n1"))
        n2 = normas.select(F.col("libro").alias("l2"), F.col("norma").alias("n2"))
        a = pesos.select(F.col("libro").alias("l1"), "palabra", F.col("peso").alias("p1"))
        b = pesos.select(F.col("libro").alias("l2"), "palabra", F.col("peso").alias("p2"))

        # Similitud coseno entre todas las parejas de libros
        sim = (a.join(b, "palabra")
                .groupBy("l1", "l2").agg(F.sum(F.col("p1") * F.col("p2")).alias("punto"))
                .join(n1, "l1").join(n2, "l2")
                .withColumn("sim", F.col("punto") / (F.col("n1") * F.col("n2"))))
        ids = [i for i, _ in items]
        matriz = sim.groupBy("l1").pivot("l2", ids).agg(F.first("sim")).na.fill(0.0)

        # Se guardan en disco (toPandas evita depender de Hadoop/winutils en Windows)
        pesos.toPandas().to_parquet(PESOS, index=False)
        matriz.toPandas().to_parquet(SIMILITUDES, index=False)
    finally:
        spark.stop()
    return {"libros": N}


# --------------------------------------------------------------------------- #
# Paso 3 y 4: consultas leyendo solo los archivos guardados
# --------------------------------------------------------------------------- #
def _verificar(ruta):
    if not ruta.exists():
        raise FileNotFoundError("Primero calcula la matriz de similitudes (paso 2).")


def palabras_representativas(libro_id, n):
    _verificar(PESOS)
    df = pd.read_parquet(PESOS, filters=[("libro", "==", libro_id)])
    top = df.nlargest(n, "peso")
    return [{"palabra": r.palabra, "peso": round(float(r.peso), 2)} for r in top.itertuples()]


def recomendar(libro_id, n):
    _verificar(SIMILITUDES)
    m = pd.read_parquet(SIMILITUDES).set_index("l1")
    if libro_id not in m.index:
        raise ValueError("Ese libro no tiene datos en la matriz. Vuelve a calcularla.")
    fila = m.loc[libro_id].drop(labels=[libro_id]).sort_values(ascending=False).head(n)
    nombres = titulos()
    return [{"id": i, "titulo": nombres.get(i, i), "similitud": round(float(s), 4)}
            for i, s in fila.items()]
