// Pipeline DevSecOps - SecureDev (OCY1102 Eva3)
// Requisitos del agente: Docker CLI + acceso al socket, Python 3 con venv.
pipeline {
agent any
options { timestamps(); buildDiscarder(logRotator(numToKeepStr: '10')) }
environment {
ZAP_IMAGE = 'ghcr.io/zaproxy/zaproxy:stable'
NET       = 'securedev_net'
TMPDIR    = "${WORKSPACE}/.tmp"
}
stages {
stage('Checkout') { steps { checkout scm } }

stage('Build') {
  steps {
    sh 'mkdir -p .tmp && python3 -m venv .venv && .venv/bin/python -m pip install --break-system-packages --no-cache-dir -q -r requirements-dev.txt && .venv/bin/python -m pip install --break-system-packages --force-reinstall --no-binary :all: -q tomli'
    sh 'docker build -t securedev-app:${BUILD_NUMBER} -t securedev-app:latest .'
  }
}

stage('Pruebas') {
  parallel {
    stage('Unit + seguridad (pytest)') {
      steps { sh '.venv/bin/python -m pytest -q --junitxml=reports/pytest.xml' }
      post { always { junit 'reports/pytest.xml' } }
    }
    stage('SAST - Bandit') {
      steps {
        // Baseline: código original (evidencia del hallazgo, no rompe el build)
        sh '.venv/bin/python -m bandit -r vulnerable -f json -o reports/bandit_baseline.json || true'
        // Gate: código corregido, falla si hay severidad media o alta
        sh '.venv/bin/python -m bandit -r app -ll -f json -o reports/bandit_fixed.json'
      }
    }
    stage('Dependencias - pip-audit') {
      steps { sh '.venv/bin/python -m pip_audit -r requirements.txt -f json -o reports/pip_audit.json' }
    }
  }
}

stage('Deploy') {
  steps {
    withCredentials([string(credentialsId: 'grafana-admin-password', variable: 'GRAFANA_ADMIN_PASSWORD')]) {
      sh 'docker compose up -d --build'
    }
    sh 'sleep 10 && docker run --rm --network ${NET} curlimages/curl -fsS http://app_secure:5000/ >/dev/null'
  }
}

stage('DAST - OWASP ZAP') {
  steps {
    // Escaneo activo sobre el baseline vulnerable: debe ENCONTRAR hallazgos (evidencia). -I: no falla por warnings.
    sh '''
      docker run --rm --network ${NET} -v "${WORKSPACE}/reports:/zap/wrk:rw" ${ZAP_IMAGE} \
        zap-full-scan.py -t http://app_vulnerable:5000 -m 2 -T 8 -I \
        -J zap_vulnerable.json -r zap_vulnerable.html || true
    '''
    // Escaneo sobre la versión corregida: gate, falla si queda alguna alerta ALTA
    sh '''
      docker run --rm --network ${NET} -v "${WORKSPACE}/reports:/zap/wrk:rw" ${ZAP_IMAGE} \
        zap-full-scan.py -t http://app_secure:5000 -m 2 -T 8 -I \
        -J zap_secure.json -r zap_secure.html || true
    '''
    sh 'python3 scripts/check_zap.py reports/zap_secure.json'
  }
}
}
post {
always { archiveArtifacts artifacts: 'reports/**', allowEmptyArchive: true }
failure { echo 'Pipeline FALLÓ: revisar reportes archivados (Bandit / pip-audit / ZAP).' }
}
}
