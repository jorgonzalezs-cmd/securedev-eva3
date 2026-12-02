"""Versión corregida: consulta parametrizada, validación de entrada, mínimo privilegio de datos,
manejo seguro de errores y cabeceras HTTP de seguridad."""
import re
import sqlite3
from contextlib import closing

from flask import Flask, jsonify, request, Response

from db_init import get_db_path
from metrics import REQUESTS, SUSPICIOUS, INVALID, looks_suspicious, metrics_payload

app = Flask(__name__)
USERNAME_RE = re.compile(r"[A-Za-z0-9_.-]{3,32}")  # lista blanca (allow-list)


@app.after_request
def security_headers(resp):
    resp.headers["Content-Security-Policy"] = "default-src 'none'; form-action 'self'; frame-ancestors 'none'"
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["X-Frame-Options"] = "DENY"
    resp.headers["Referrer-Policy"] = "no-referrer"
    resp.headers["Cache-Control"] = "no-store"
    resp.headers["Permissions-Policy"] = "geolocation=(), camera=(), microphone=()"
    return resp


@app.get("/")
def index():
    REQUESTS.labels("/", "200").inc()
    return Response(
        '<h1>SecureDev - SEGURA</h1><form action="/user" method="get">'
        '<input name="username"><button>Buscar</button></form>'
        '<a href="/user?username=alice">alice</a>',
        mimetype="text/html",
    )


@app.get("/user")
def get_user():
    username = request.args.get("username", "")
    if not USERNAME_RE.fullmatch(username):
        INVALID.labels("/user").inc()
        if looks_suspicious(username):
            SUSPICIOUS.labels("/user").inc()
            app.logger.warning("Posible SQLi bloqueado desde %s: %r", request.remote_addr, username[:80])
        REQUESTS.labels("/user", "400").inc()
        return jsonify(error="Parámetro 'username' inválido"), 400

    try:
        with closing(sqlite3.connect(get_db_path())) as conn:
            conn.row_factory = sqlite3.Row
            # Consulta parametrizada + solo columnas necesarias (sin password_hash)
            rows = conn.execute(
                "SELECT id, username, email FROM users WHERE username = ?", (username,)
            ).fetchall()
    except sqlite3.Error:
        app.logger.exception("Error de base de datos")
        REQUESTS.labels("/user", "500").inc()
        return jsonify(error="Error interno"), 500  # sin filtrar detalles internos

    REQUESTS.labels("/user", "200").inc()
    return jsonify([dict(r) for r in rows])


@app.get("/metrics")
def metrics():
    body, ctype = metrics_payload()
    return Response(body, mimetype=ctype)
