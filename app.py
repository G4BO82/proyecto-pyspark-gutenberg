from flask import Flask, jsonify, render_template, request

import descargar
import procesamiento

app = Flask(__name__)


def entero(clave, minimo=1, maximo=None):
    try:
        v = int(request.get_json(silent=True).get(clave))
    except (TypeError, ValueError, AttributeError):
        raise ValueError("Escribe un número entero.")
    if v < minimo or (maximo and v > maximo):
        raise ValueError(f"El número debe estar entre {minimo} y {maximo or 'más'}.")
    return v


def libro_valido():
    libro = str((request.get_json(silent=True) or {}).get("libro", ""))
    if libro not in procesamiento.titulos():
        raise ValueError("Elige un libro de la lista.")
    return libro


def responder(fn):
    try:
        return jsonify(fn())
    except Exception as e:  # el mensaje llega tal cual a la interfaz
        return jsonify(error=str(e)), 400


@app.after_request
def agregar_headers_no_cache(respuesta):
    respuesta.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    respuesta.headers["Pragma"] = "no-cache"
    respuesta.headers["Expires"] = "0"
    return respuesta


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/libros")
def libros():
    return jsonify(procesamiento.leer_catalogo())


@app.post("/api/descargar")
def api_descargar():
    def hacer():
        catalogo, omitidos = descargar.descargar_libros(entero("n", 1, 100))
        return {"descargados": len(catalogo), "omitidos": omitidos}
    return responder(hacer)


@app.post("/api/calcular")
def api_calcular():
    return responder(procesamiento.calcular_similitudes)


@app.post("/api/describir")
def api_describir():
    return responder(lambda: {"palabras": procesamiento.palabras_representativas(libro_valido(), entero("n"))})


@app.post("/api/recomendar")
def api_recomendar():
    return responder(lambda: {"libros": procesamiento.recomendar(libro_valido(), entero("n"))})


if __name__ == "__main__":
    app.run(debug=False, port=5000)
