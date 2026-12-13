# Instalación y uso del proyecto

## Requisitos

- **Python 3.11 o superior** (al instalar, marcar *"Add Python to PATH"*)
- **Java 17** (o Java 8 / 11; lo necesita PySpark). Verifica con `java -version`
- Conexión a internet (para instalar las librerías; PySpark pesa ~450 MB)

## Pasos en Windows

1. Obtén el proyecto:

```bat
git clone https://github.com/G4BO82/proyecto-pyspark-gutenberg.git
cd proyecto-pyspark-gutenberg
```

O descarga el ZIP y descomprímelo.

2. Crea el entorno virtual e instala las dependencias:

```bat
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

> ⚠️ No copies las carpetas `venv/` ni `datos/`; se crean en cada computadora. Ambas están en `.gitignore`.

3. Ejecuta la aplicación:

```bat
python app.py
```

4. Abre el navegador en:

```
http://127.0.0.1:5000
```

## Uso de la aplicación

Desde la interfaz web, sigue los 4 pasos en orden:

1. **Descargar libros** — elige cuántos (1 a 100) y descarga del top de Gutenberg.
2. **Calcular similitudes** — PySpark calcula los pesos y la matriz de similitud coseno (puede tardar un par de minutos).
3. **Describir un libro** — elige un libro y muestra sus palabras más representativas.
4. **Recomendar libros** — elige un libro y obtén los más parecidos.

## Notas importantes

- Los pasos 1 y 2 deben hacerse desde la web para generar la carpeta `datos/` y los archivos `.parquet`.
- Si el disco **C: está casi lleno**, la instalación de PySpark puede fallar. En ese caso, mueve los temporales a otro disco.
- PySpark 4.3 avisa que aún no soporta plenamente `pandas >= 3.0`, pero la aplicación funciona igual.

## En VS Code

1. Abre la carpeta del proyecto
2. Selecciona el intérprete `venv\Scripts\python.exe`
3. Pulsa **F5** (configuración *"Flask: app.py"*)
4. Abre http://127.0.0.1:5000 en el navegador
