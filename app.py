"""OrderFlow: a small order-management module for an ERP-style app.

Flask REST API plus a React front end (served from the same app). Create orders,
move them through new -> packed -> shipped, and read a summary of counts and
revenue. Synthetic demo data only, no accounts. AI-assisted project.
"""
import os
import sqlite3

from flask import Flask, g, jsonify, request, Response

from page import PAGE

STATUSES = ("new", "packed", "shipped")
NEXT = {"new": "packed", "packed": "shipped"}


def create_app(db_path=None):
    app = Flask(__name__)
    app.config["DB_PATH"] = db_path or os.environ.get("ORDERFLOW_DB", "/tmp/orderflow.db")

    def db():
        if "db" not in g:
            g.db = sqlite3.connect(app.config["DB_PATH"])
            g.db.row_factory = sqlite3.Row
            g.db.executescript(
                "CREATE TABLE IF NOT EXISTS orders("
                "id INTEGER PRIMARY KEY, customer TEXT NOT NULL, item TEXT NOT NULL,"
                "qty INTEGER NOT NULL, unit_price REAL NOT NULL, status TEXT NOT NULL DEFAULT 'new');")
        return g.db

    @app.teardown_appcontext
    def close(_e):
        c = g.pop("db", None)
        if c is not None:
            c.close()

    def err(m, code=400):
        return jsonify({"error": m}), code

    def view(r):
        return {"id": r["id"], "customer": r["customer"], "item": r["item"], "qty": r["qty"],
                "unit_price": r["unit_price"], "total": round(r["qty"] * r["unit_price"], 2),
                "status": r["status"], "next_status": NEXT.get(r["status"])}

    @app.get("/")
    def index():
        return Response(PAGE, mimetype="text/html")

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok", "service": "orderflow"})

    @app.get("/api/orders")
    def list_orders():
        status = request.args.get("status")
        if status and status not in STATUSES:
            return err("unknown status filter")
        sql = "SELECT * FROM orders" + (" WHERE status=?" if status else "") + " ORDER BY id DESC"
        rows = db().execute(sql, (status,) if status else ()).fetchall()
        return jsonify({"orders": [view(r) for r in rows]})

    @app.post("/api/orders")
    def add_order():
        d = request.get_json(silent=True) or {}
        customer = str(d.get("customer", "")).strip()
        item = str(d.get("item", "")).strip()
        qty = d.get("qty")
        price = d.get("unit_price")
        if not customer or len(customer) > 60 or not item or len(item) > 60:
            return err("customer and item are required (max 60 chars)")
        if not isinstance(qty, int) or isinstance(qty, bool) or not 1 <= qty <= 10000:
            return err("qty must be a whole number between 1 and 10000")
        if not isinstance(price, (int, float)) or isinstance(price, bool) or price < 0:
            return err("unit_price must be a number >= 0")
        cur = db().execute("INSERT INTO orders(customer,item,qty,unit_price,status) VALUES (?,?,?,?, 'new')",
                           (customer, item, qty, float(price)))
        db().commit()
        row = db().execute("SELECT * FROM orders WHERE id=?", (cur.lastrowid,)).fetchone()
        return jsonify(view(row)), 201

    @app.post("/api/orders/<int:oid>/status")
    def advance(oid):
        row = db().execute("SELECT * FROM orders WHERE id=?", (oid,)).fetchone()
        if not row:
            return err("not found", 404)
        d = request.get_json(silent=True) or {}
        wanted = d.get("status")
        if wanted not in STATUSES:
            return err("status must be one of new, packed, shipped")
        if wanted != NEXT.get(row["status"]):
            return err("cannot move from %s to %s" % (row["status"], wanted), 409)
        db().execute("UPDATE orders SET status=? WHERE id=?", (wanted, oid))
        db().commit()
        return jsonify(view(db().execute("SELECT * FROM orders WHERE id=?", (oid,)).fetchone()))

    @app.get("/api/summary")
    def summary():
        rows = db().execute("SELECT status, COUNT(*) c, SUM(qty*unit_price) v FROM orders GROUP BY status").fetchall()
        counts = {s: 0 for s in STATUSES}
        revenue = 0.0
        for r in rows:
            counts[r["status"]] = r["c"]
            revenue += r["v"] or 0.0
        return jsonify({"counts": counts, "orders": sum(counts.values()), "revenue": round(revenue, 2)})

    return app


app = create_app()

if __name__ == "__main__":
    app.run()
