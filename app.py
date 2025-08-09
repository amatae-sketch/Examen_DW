from flask import Flask, jsonify, request, render_template
from flask_cors import CORS
from models import Reto, Dificultad, Estado, SessionLocal, init_db

app = Flask(__name__)
CORS(app)

# Inicializar DB al arrancar
init_db()

@app.route("/")
def home():
    return render_template("index.html")

# ---- API ----
@app.route("/api/retos", methods=["GET"])
def listar_retos():
    """?categoria=...&dificultad=... (opcionales)"""
    categoria = request.args.get("categoria")
    dificultad = request.args.get("dificultad")
    session = SessionLocal()
    try:
        q = session.query(Reto)
        if categoria:
            q = q.filter(Reto.categoria == categoria)
        if dificultad:
            # validar valor
            dificultad = dificultad.lower()
            if dificultad not in ("bajo", "medio", "alto"):
                return jsonify({"error": "dificultad inválida"}), 400
            q = q.filter(Reto.dificultad == Dificultad[dificultad])
        data = [{
            "id": r.id,
            "titulo": r.titulo,
            "descripcion": r.descripcion,
            "categoria": r.categoria,
            "dificultad": r.dificultad.value,
            "estado": r.estado.value
        } for r in q.order_by(Reto.id.desc()).all()]
        return jsonify(data)
    finally:
        session.close()

@app.route("/api/retos", methods=["POST"])
def crear_reto():
    body = request.get_json(force=True)
    req = ["titulo", "descripcion", "categoria", "dificultad", "estado"]
    if any(k not in body or not str(body[k]).strip() for k in req):
        return jsonify({"error": "Todos los campos son obligatorios"}), 400

    try:
        dificultad = Dificultad[body["dificultad"].lower()]
        estado = Estado[body["estado"].replace(" ", "_").lower()]
    except KeyError:
        return jsonify({"error": "Valores inválidos en dificultad/estado"}), 400

    session = SessionLocal()
    try:
        r = Reto(
            titulo=body["titulo"].strip(),
            descripcion=body["descripcion"].strip(),
            categoria=body["categoria"].strip(),
            dificultad=dificultad,
            estado=estado
        )
        session.add(r)
        session.commit()
        return jsonify({"id": r.id}), 201
    finally:
        session.close()

@app.route("/api/retos/<int:reto_id>", methods=["PATCH"])
def actualizar_estado(reto_id):
    body = request.get_json(force=True)
    if "estado" not in body:
        return jsonify({"error": "Falta 'estado'"}), 400

    try:
        estado = Estado[body["estado"].replace(" ", "_").lower()]
    except KeyError:
        return jsonify({"error": "Estado inválido"}), 400

    session = SessionLocal()
    try:
        r = session.get(Reto, reto_id)
        if not r:
            return jsonify({"error": "No existe"}), 404
        r.estado = estado
        session.commit()
        return jsonify({"ok": True})
    finally:
        session.close()

@app.route("/api/retos/<int:reto_id>", methods=["DELETE"])
def eliminar_reto(reto_id):
    session = SessionLocal()
    try:
        r = session.get(Reto, reto_id)
        if not r:
            return jsonify({"error": "No existe"}), 404
        session.delete(r)
        session.commit()
        return jsonify({"ok": True})
    finally:
        session.close()

if __name__ == "__main__":
    
     app.run(debug=True, host="127.0.0.1", port=5000)
