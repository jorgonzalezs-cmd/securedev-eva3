"""Métricas Prometheus + detección simple de patrones de inyección SQL (solo para monitoreo)."""
import re
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST

REQUESTS = Counter("app_requests_total", "Total de requests", ["endpoint", "status"])
SUSPICIOUS = Counter("app_suspicious_input_total", "Entradas con patrones de SQLi", ["endpoint"])
INVALID = Counter("app_invalid_input_total", "Entradas rechazadas por validación", ["endpoint"])

_SQLI_RE = re.compile(r"('|--|;|/\*|\bunion\b|\bselect\b|\bdrop\b|\bor\b\s+\S+\s*=)", re.IGNORECASE)


def looks_suspicious(value: str) -> bool:
    return bool(_SQLI_RE.search(value or ""))


def metrics_payload():
    return generate_latest(), CONTENT_TYPE_LATEST
