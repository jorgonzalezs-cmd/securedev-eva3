"""Falla (exit 1) si el reporte JSON de ZAP contiene alertas de riesgo ALTO. Uso: check_zap.py reporte.json"""
import json
import sys

data = json.load(open(sys.argv[1], encoding="utf-8"))
alerts = [a for s in data.get("site", []) for a in s.get("alerts", [])]
by_risk = {}
for a in alerts:
    level = a["riskdesc"].split(" ")[0]
    by_risk[level] = by_risk.get(level, 0) + 1
print("Resumen ZAP:", by_risk or "sin alertas")
high = sorted({a["name"] for a in alerts if a.get("riskcode") == "3"})
if high:
    print("ALERTAS ALTAS:", ", ".join(high))
    sys.exit(1)
