from flask import Flask, render_template, jsonify, request, g
import sqlite3
import os

app = Flask(__name__)

DB_PATH = os.path.join(os.path.dirname(__file__), "database.db")


def get_db():
    """Abre una conexión a SQLite reutilizable durante la petición."""
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """Crea las tablas si no existen."""
    db = sqlite3.connect(DB_PATH)
    db.execute("""
        CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            categoria TEXT,
            precio REAL NOT NULL,
            precio_anterior REAL,
            imagen TEXT,
            codigo TEXT
        )
    """)
    db.execute("""
        CREATE TABLE IF NOT EXISTS pedidos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre_cliente TEXT NOT NULL,
            telefono TEXT,
            direccion TEXT,
            total REAL NOT NULL,
            fecha TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    db.execute("""
        CREATE TABLE IF NOT EXISTS pedido_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pedido_id INTEGER NOT NULL,
            producto_id INTEGER NOT NULL,
            cantidad INTEGER NOT NULL,
            precio_unitario REAL NOT NULL,
            FOREIGN KEY (pedido_id) REFERENCES pedidos (id),
            FOREIGN KEY (producto_id) REFERENCES productos (id)
        )
    """)
    db.commit()
    db.close()


# ──────────────────────────────
# RUTAS DE PÁGINAS
# ──────────────────────────────
@app.route("/")
def home():
    return render_template("index.html")


# ──────────────────────────────
# API DE PRODUCTOS
# ──────────────────────────────
@app.route("/api/productos", methods=["GET"])
def listar_productos():
    db = get_db()
    filas = db.execute("SELECT * FROM productos").fetchall()
    return jsonify([dict(f) for f in filas])


@app.route("/api/productos", methods=["POST"])
def crear_producto():
    data = request.get_json(force=True)
    db = get_db()
    cur = db.execute(
        "INSERT INTO productos (nombre, categoria, precio, precio_anterior, imagen, codigo) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (
            data.get("nombre"),
            data.get("categoria"),
            data.get("precio"),
            data.get("precio_anterior"),
            data.get("imagen"),
            data.get("codigo"),
        ),
    )
    db.commit()
    return jsonify({"id": cur.lastrowid}), 201


# ──────────────────────────────
# API DE PEDIDOS (checkout del carrito)
# ──────────────────────────────
@app.route("/api/pedidos", methods=["POST"])
def crear_pedido():
    data = request.get_json(force=True)
    items = data.get("items", [])
    total = sum(i["precio_unitario"] * i["cantidad"] for i in items)

    db = get_db()
    cur = db.execute(
        "INSERT INTO pedidos (nombre_cliente, telefono, direccion, total) VALUES (?, ?, ?, ?)",
        (data.get("nombre_cliente"), data.get("telefono"), data.get("direccion"), total),
    )
    pedido_id = cur.lastrowid

    for item in items:
        db.execute(
            "INSERT INTO pedido_items (pedido_id, producto_id, cantidad, precio_unitario) "
            "VALUES (?, ?, ?, ?)",
            (pedido_id, item["producto_id"], item["cantidad"], item["precio_unitario"]),
        )

    db.commit()
    return jsonify({"pedido_id": pedido_id, "total": total}), 201


@app.route("/api/pedidos/<int:pedido_id>", methods=["GET"])
def ver_pedido(pedido_id):
    db = get_db()
    pedido = db.execute("SELECT * FROM pedidos WHERE id = ?", (pedido_id,)).fetchone()
    if pedido is None:
        return jsonify({"error": "Pedido no encontrado"}), 404
    items = db.execute(
        "SELECT * FROM pedido_items WHERE pedido_id = ?", (pedido_id,)
    ).fetchall()
    return jsonify({"pedido": dict(pedido), "items": [dict(i) for i in items]})


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
