# SecureDev – Pipeline DevSecOps (OCY1102 · Evaluación 3)

Corrige el código vulnerable (SQL Injection) y lo rodea de un pipeline Jenkins + Docker con SAST, DAST (OWASP ZAP),
gestión de dependencias (Dependabot), monitoreo (Prometheus + Grafana) y trazabilidad.

## Estructura
| Ruta | Contenido |
|---|---|
| `vulnerable/` | Código original (`vulnerable_sql_injection.py`) y su envoltura web `app_vulnerable.py` (baseline para ZAP) |
| `app/` | Código corregido (`app_secure.py`, `secure_sql_injection.py`), métricas y base de datos de ejemplo |
| `tests/` | Pruebas pytest (SQLi bloqueada, no filtra hash, cabeceras, métricas) |
| `Jenkinsfile`, `jenkins/` | Pipeline y entorno Jenkins con Docker |
| `docker-compose.yml`, `monitoring/` | Apps + Prometheus + Grafana (dashboard provisionado) |
| `.github/` | `dependabot.yml` + workflow que valida cada PR de Dependabot |
| `scripts/` | `demo_exploit.sh`, `check_zap.py` (gate de ZAP) |
| `docs/INFORME_BORRADOR.md` | Borrador del informe mapeado a la rúbrica |
| `reports/` | Aquí quedan los reportes (ZAP, Bandit, pip-audit) |

## Ejecución local (todo en tu PC)
```bash
cp .env.example .env            # cambia GRAFANA_ADMIN_PASSWORD
pip install -r requirements-dev.txt
pytest -q && bandit -r app -ll && pip-audit -r requirements.txt

docker compose up -d --build    # 5001 vulnerable · 5002 segura · 9090 Prometheus · 3000 Grafana
./scripts/demo_exploit.sh | tee reports/evidencia_explotacion.txt
```
Grafana: http://localhost:3000 (usuario `admin`, clave de tu `.env`) → carpeta **SecureDev**.

## Jenkins
```bash
sudo mkdir -p /var/jenkins_home && sudo chown 1000:1000 /var/jenkins_home
cd jenkins && docker compose up -d --build     # http://localhost:8080
```
1. Desbloquea Jenkins (`docker compose logs jenkins` muestra la clave inicial) e instala los plugins sugeridos.
2. Crea la credencial **Secret text** con ID `grafana-admin-password`.
3. Nuevo ítem → **Pipeline** → *Pipeline script from SCM* → tu repo → `Jenkinsfile`.
4. **Build Now** y guarda capturas de cada etapa (Blue Ocean o Stage View).

## Dependabot
Sube el repo a GitHub y activa *Settings → Code security → Dependabot alerts / version updates*. El archivo
`.github/dependabot.yml` ya está listo; cada PR que abra dispara `.github/workflows/ci.yml`.

> ⚠️ `app_vulnerable` es vulnerable a propósito: solo se publica en `127.0.0.1`. No lo expongas a Internet.
