from flask import Flask, render_template, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///pos_pizzeria.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)


class Orden(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombre_cliente = db.Column(db.String(100), nullable=False)
    telefono = db.Column(db.String(20), nullable=False)
    fecha_hora = db.Column(db.DateTime, default=datetime.utcnow)
    total = db.Column(db.Float, nullable=False)
    pizzas = db.Column(db.Text, nullable=False)  # se guarda como string (lista de dicts)


with app.app_context():
    db.create_all()


@app.route("/")
def pos():
    return render_template("pos.html")


@app.route("/orden", methods=["POST"])
def crear_orden():
    data = request.json

    orden = Orden(
        nombre_cliente=data["nombre_cliente"],
        telefono=data["telefono"],
        total=data["total"],
        pizzas=str(data["pizzas"]),
    )
    db.session.add(orden)
    db.session.commit()

    # Simulación de impresión (luego aquí se manda a la impresora térmica)
    print("\n" + "=" * 40)
    print("🖨️  TICKET")
    print("-" * 30)
    for p in data["pizzas"]:
        linea = f"{p['cantidad']} - {p['nombre']}"
        if p["extras"]:
            linea += f" (+{', '.join(p['extras'])})"
        if p["sin"]:
            linea += f" (-{', '.join(p['sin'])})"
        print(linea)
    print()
    print(f"CLIENTE : {data['nombre_cliente']}")
    print(f"CELULAR : {data['telefono']}")
    print(f"FECHA   : {datetime.now().strftime('%d/%m/%Y %I:%M %p')}")
    print(f"TOTAL   : ${data['total']}")
    print("-" * 30)
    print("=" * 40 + "\n")

    return jsonify({"ok": True, "id": orden.id})


if __name__ == "__main__":
    print("🚀 POS Pizzería corriendo en http://0.0.0.0:5000")
    app.run(host="0.0.0.0", port=5000, debug=True)
