import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))

PAYLOADS = [
    "' OR '1'='1",
    "' OR 1=1 --",
    "admin'--",
    "' UNION SELECT 1,username,password_hash FROM users --",
    "alice'; DROP TABLE users; --",
]


@pytest.fixture()
def client(tmp_path, monkeypatch):
    db = tmp_path / "test.db"
    monkeypatch.setenv("DB_PATH", str(db))
    import db_init
    db_init.init_db(str(db))
    from app_secure import app
    app.config["TESTING"] = True
    return app.test_client()


def test_usuario_legitimo(client):
    r = client.get("/user?username=alice")
    assert r.status_code == 200
    data = r.get_json()
    assert len(data) == 1 and data[0]["username"] == "alice"


def test_no_expone_hash(client):
    body = client.get("/user?username=alice").get_data(as_text=True)
    assert "password_hash" not in body and "scrypt" not in body and "pbkdf2" not in body


@pytest.mark.parametrize("payload", PAYLOADS)
def test_sqli_bloqueada(client, payload):
    r = client.get("/user", query_string={"username": payload})
    assert r.status_code == 400
    assert len(client.get("/user?username=bob").get_json()) == 1  # la tabla sigue intacta


def test_cabeceras_seguridad(client):
    h = client.get("/").headers
    assert h["X-Content-Type-Options"] == "nosniff"
    assert "Content-Security-Policy" in h and h["X-Frame-Options"] == "DENY"


def test_metricas_registran_intentos(client):
    client.get("/user", query_string={"username": "' OR '1'='1"})
    assert "app_suspicious_input_total" in client.get("/metrics").get_data(as_text=True)
