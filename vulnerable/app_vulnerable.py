"""BASELINE INTENCIONALMENTE VULNERABLE (solo laboratorio). Envuelve la consulta original en una API web
para que OWASP ZAP pueda atacarla. NO desplegar fuera de localhost."""
import sqlite3

from flask import Flask, jsonify, request, Response

from db_init import get_db_path
from metrics import REQUESTS, SUSPICIOUS, looks_suspicious, metrics_payload

app = Flask(__name__)


@app.get("/")
def index():
    REQUESTS.labels("/", "200").inc()
    return Response(
        '<h1>SecureDev - VULNERABLE</h1><form action="/user" method="get">'
        '<input name="username"><button>Buscar</button></form>'
        '<a href="/user?username=alice">alice</a>',
        mimetype="text/html",
    )


@app.get("/user")
def get_user():
    username = request.args.get("username", "")
    if looks_suspicious(username):
        SUSPICIOUS.labels("/user").inc()
    conn = sqlite3.connect(get_db_path())
    cursor = conn.cursor()
    # VULNERABILIDAD: concatenación directa (igual al código original)
    query = f"SELECT * FROM users WHERE username = '{username}'"
    try:
        rows = cursor.execute(query).fetchall()
    except sqlite3.Error as exc:
        REQUESTS.labels("/user", "500").inc()
        return jsonify(error=str(exc), query=query), 500  # VULNERABILIDAD: filtra detalles
    REQUESTS.labels("/user", "200").inc()
    return jsonify(rows)


@app.get("/metrics")
def metrics():
    body, ctype = metrics_payload()
    return Response(body, mimetype=ctype)
