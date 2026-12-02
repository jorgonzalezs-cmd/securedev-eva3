# Evaluación Parcial N°3 – OCY1102 Ciberseguridad en Desarrollo
**Explotación y Mitigación de Vulnerabilidades Web** · Estudiante: [NOMBRE] · Fecha: [FECHA]

> Borrador mapeado a la rúbrica. Trasládalo al formato **Eva3** oficial. Todo lo marcado **[EVIDENCIA]** debe salir de TU ejecución
> (captura o salida pegada): no copies resultados ajenos.

## 1. Resumen ejecutivo (contexto SecureDev)
Se implementó un pipeline CI/CD en Jenkins + Docker con etapas de construcción, pruebas (pytest, Bandit, pip-audit), despliegue y DAST con OWASP ZAP;
monitoreo con Prometheus/Grafana y gestión de dependencias con Dependabot. El código vulnerable entregado (inyección SQL) fue corregido y verificado.
*(Rúbrica: IL 3.1 – 3.4)*

## 2. Revisión de seguridad del código y correcciones *(indicadores 1 y 2 – 15 % + 15 %)*
Archivo analizado: `vulnerable_sql_injection.py`.

| ID | Hallazgo | CWE / OWASP | Severidad | Línea / causa | Corrección aplicada |
|---|---|---|---|---|---|
| V1 | Inyección SQL por concatenación (f-string) de `username` | CWE-89 · A03:2021 Injection | Alta | `query = f"SELECT ... '{username}'"` | Consulta parametrizada `WHERE username = ?` |
| V2 | Sin validación de entrada | CWE-20 | Media | `input()` pasa directo a la BD | Lista blanca `[A-Za-z0-9_.-]{3,32}` (`fullmatch`) |
| V3 | `SELECT *` expone columnas sensibles (hash de contraseña, rol) | CWE-200 · A01:2021 | Media | `SELECT *` | Solo `id, username, email` |
| V4 | Conexión no se cierra si hay excepción | CWE-772 | Baja | `conn.close()` fuera de `try/finally` | `contextlib.closing` |
| V5 | Errores detallados al usuario (en la versión web) | CWE-209 | Media | `jsonify(error=str(exc), query=query)` | Mensaje genérico + log interno |
| V6 | Código se ejecuta al importar | Calidad | Baja | Sin `if __name__ == "__main__"` | Función `main()` |
| V7 | Faltan cabeceras HTTP de seguridad (versión web) | CWE-693 · A05:2021 | Baja | Respuestas sin CSP/XFO/nosniff | `after_request` con cabeceras |

**Revisiones continuas por etapa del SDLC** (tabla de trazabilidad):

| Etapa SDLC | Control | Herramienta | Evidencia |
|---|---|---|---|
| Diseño | Modelado de amenazas (STRIDE: *Tampering/Info. Disclosure*) | Revisión manual | [EVIDENCIA] |
| Codificación | Revisión manual + validación + parametrización | Código | diff original vs corregido |
| Build | SAST | Bandit (B608 / CWE-89 en original; 0 hallazgos en corregido) | `reports/bandit_*.json` |
| Pruebas | Pruebas de seguridad automatizadas | pytest (5 payloads SQLi) | `reports/pytest.xml` |
| Dependencias | SCA | pip-audit + Dependabot | `reports/pip_audit.json` |
| Despliegue | DAST | OWASP ZAP | `reports/zap_*.html` |
| Operación | Monitoreo / detección | Prometheus + Grafana | capturas dashboard |

Evidencia de explotación antes/después: salida de `scripts/demo_exploit.sh` **[EVIDENCIA]**
(esperado: en la versión vulnerable el payload `' OR '1'='1` devuelve todos los registros; en la corregida responde HTTP 400).

## 3. Pruebas automatizadas de seguridad – OWASP ZAP *(indicador 3 – 15 %)*
- Integración: etapa *DAST* del `Jenkinsfile` (`zap-full-scan.py`, imagen `ghcr.io/zaproxy/zaproxy:stable`).
- Resultados sobre la app vulnerable **[EVIDENCIA: tabla con alertas reales de `zap_vulnerable.html`]**

| Alerta ZAP | Riesgo | URL / parámetro | Mitigación indicada | Estado en versión corregida |
|---|---|---|---|---|
| [copiar del reporte] | | | | |

- Resultados sobre la app corregida **[EVIDENCIA `zap_secure.html`]**, y gate `check_zap.py` (falla ante riesgo ALTO).
- Cómo se mitiga cada alerta: consulta parametrizada, validación, cabeceras, errores genéricos.
- Si ZAP reporta alertas que aún no corregiste (p. ej. cabeceras o `Server`), documenta cuáles quedan y el plan.

## 4. Monitorización del entorno de producción – Grafana *(indicador 4 – 15 %)*
- Arquitectura: apps → `/metrics` → Prometheus (scrape 5 s) → Grafana (dashboard *SecureDev – Seguridad en producción*).
- Paneles: intentos de SQLi detectados, requests/s, errores 4xx/5xx, entradas rechazadas.
- Prueba en vivo: ejecutar `demo_exploit.sh` y el escaneo ZAP mientras observas el dashboard **[EVIDENCIA: capturas con hora]**.
- Registro de incidentes:

| Fecha/hora | Incidente detectado | Fuente (panel/log) | Acción de respuesta | Resultado |
|---|---|---|---|---|
| [ ] | Pico de entradas con patrón SQLi | Panel 1 | Bloqueo por validación (HTTP 400); revisar logs `docker compose logs app_secure` | |

## 5. Gestión de dependencias – Dependabot *(indicador 5 – 20 %)*
- `requirements.txt` con versiones fijadas; `.github/dependabot.yml` (pip, docker, docker-compose; frecuencia semanal).
- Verificación de que las actualizaciones no introducen vulnerabilidades: cada PR ejecuta `.github/workflows/ci.yml` (pytest + Bandit + pip-audit).
- Tabla de actualizaciones **[EVIDENCIA: PRs reales de Dependabot o alertas en GitHub]**:

| Paquete | Versión inicial | Versión final | Motivo (CVE/aviso) | Resultado CI |
|---|---|---|---|---|
| [ ] | | | | |

- `pip-audit` sobre las dependencias fijadas **[EVIDENCIA: salida de tu ejecución]**.

## 6. Documentación y trazabilidad *(indicador 6 – 20 %)*
Matriz de trazabilidad hallazgo → control → prueba → evidencia:

| Hallazgo | Commit/PR | Prueba que lo verifica | Reporte |
|---|---|---|---|
| V1 SQLi | [hash] | `test_sqli_bloqueada`, ZAP SQL Injection, Bandit B608 | pytest.xml, zap_*.html, bandit_*.json |
| V3 Exposición de datos | [hash] | `test_no_expone_hash` | pytest.xml |
| V7 Cabeceras | [hash] | `test_cabeceras_seguridad`, ZAP | pytest.xml, zap_*.html |
| Dependencias | [PR #] | pip-audit, CI | pip_audit.json |

Incluir: historial de builds Jenkins (nº de build, resultado, fecha) **[EVIDENCIA]**, historial de commits y enlace al repositorio.

## 7. Conclusiones y mejoras futuras
Resultado obtenido, riesgos residuales (p. ej. falta de HTTPS/WAF, autenticación en `/metrics`, rate limiting), lecciones aprendidas.

## 8. Anexos
Código original, código corregido (diff), `Jenkinsfile`, `docker-compose.yml`, `dependabot.yml`, capturas.
