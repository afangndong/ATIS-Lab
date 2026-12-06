// Declarative Pipeline (Groovy-DSL). Reihenfolge: bauen -> Nexus -> TEST -> Freigabe -> PROD
pipeline {
    agent any

    options {
        timestamps()
        disableConcurrentBuilds() 
        timeout(time: 45, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '20'))
    }

    triggers { pollSCM('H/2 * * * *') }

    parameters {
        string(name: 'DEPLOY_VERSION', defaultValue: '',
               description: 'Leer = neu bauen. Sonst vorhandene Version aus Nexus ausrollen (Rollback).')
        booleanParam(name: 'DEPLOY_PROD', defaultValue: false,
                     description: 'Nach TEST auch auf PROD ausrollen (mit manueller Freigabe)')
        booleanParam(name: 'SIMULATE_FAILURE', defaultValue: false,
                     description: 'Uebung: Release startet ungesund, Ansible muss zurueckrollen')
        booleanParam(name: 'USE_NEXUS_PYPI', defaultValue: true,
                     description: 'Python-Pakete ueber den Nexus-Proxy laden')
    }

    environment {
        NEXUS_URL = 'http://nexus:8081'
        ANSIBLE_CONFIG = "${WORKSPACE}/ansible/ansible.cfg"
    }

    stages {
        stage('Vorbereiten') {
            steps {
                script {
                    def requested = params.DEPLOY_VERSION?.trim()
                    // Eingaben pruefen, bevor sie in einem Shell-Befehl landen.
                    if (requested && !(requested ==~ /\d+(\.\d+){3}/)) {
                        error "Ungueltige Version: ${requested}"
                    }
                    env.REQUESTED_VERSION = requested ?: ''
                }
                sh '''
                    python3 -m venv .venv
                    . .venv/bin/activate
                    echo "Python: $(python --version)"
                '''
            }
        }

        stage('Lint und Tests') {
            when { expression { !env.REQUESTED_VERSION } }
            steps {
                withNexusPip {
                    sh '''
                        . .venv/bin/activate
                        pip install --quiet -e ".[dev]"
                        ruff check src tests scripts
                        mkdir -p reports
                        pytest --junitxml=reports/junit.xml
                    '''
                }
            }
            post {
                always { junit allowEmptyResults: true, testResults: 'reports/junit.xml' }
            }
        }

        stage('Ansible pruefen') {
            steps {
                sh '''
                    cd ansible
                    ansible-playbook -i inventories/lab/hosts.yml playbooks/deploy.yml --syntax-check
                '''
            }
        }

        stage('Release bauen') {
            when { expression { !env.REQUESTED_VERSION } }
            steps {
                withNexusPip {
                    sh '''
                        . .venv/bin/activate
                        rm -rf dist
                        python scripts/build_release.py \
                            --build-number "$BUILD_NUMBER" --build-url "$BUILD_URL"
                    '''
                }
                archiveArtifacts artifacts: 'dist/*.tar.gz*, dist/*/manifest.json', fingerprint: true
            }
        }

        stage('Security-Scan') {
            when { expression { !env.REQUESTED_VERSION } }
            environment { TRIVY_CACHE_DIR = '/var/jenkins_home/trivy-cache' }
            steps {
                sh '''
                    rm -rf .scan
                    # Repo: Geheimnisse und Konfiguration, vorerst nur Bericht
                    trivy fs --scanners secret,misconfig --skip-dirs .venv --skip-dirs dist --exit-code 0 .
                    # Abhaengigkeiten des Releases: bricht bei HIGH/CRITICAL ab
                    V=$(cat dist/version.txt)
                    .venv/bin/pip install --quiet --no-index \
                    --find-links "dist/atis-demo-$V/wheelhouse" --target .scan "atis-demo==$V"
                    trivy rootfs --scanners vuln --severity HIGH,CRITICAL --exit-code 1 .scan
                '''
            }
        }



        stage('Nach Nexus veroeffentlichen') {
            when { expression { !env.REQUESTED_VERSION } }
            steps {
                withCredentials([usernamePassword(credentialsId: 'nexus-publisher',
                        usernameVariable: 'NEXUS_USER', passwordVariable: 'NEXUS_PASSWORD')]) {
                    sh 'python3 scripts/nexus_publish.py --version "$(cat dist/version.txt)"'
                }
            }
        }

        stage('Version festlegen') {
            steps {
                script {
                    env.RELEASE = env.REQUESTED_VERSION ?: readFile('dist/version.txt').trim()
                    currentBuild.displayName = "#${env.BUILD_NUMBER} - ${env.RELEASE}"
                }
            }
        }

        stage('Deploy TEST') {
            steps { deploy('test') }
        }

        stage('Smoke-Test TEST') {
            steps {
                sh 'python3 scripts/healthcheck.py http://kunde-test:8000/health --expect-version "$RELEASE"'
            }
        }

        stage('Freigabe PROD') {
            when {
                beforeInput true
                expression { params.DEPLOY_PROD }
            }
            input {
                message 'Auf PROD ausrollen?'
                ok 'Freigeben'
            }
            stages {
                stage('Deploy PROD') {
                    steps { deploy('prod') }
                }
                stage('Smoke-Test PROD') {
                    steps {
                        sh 'python3 scripts/healthcheck.py http://kunde-prod:8000/health --expect-version "$RELEASE"'
                    }
                }
            }
        }
    }

    post {
        success { echo "Erfolgreich: Version ${env.RELEASE}" }
        failure { echo 'Fehlgeschlagen: Log der roten Stage pruefen.' }
    }
}

// Hilfsfunktionen ausserhalb des pipeline-Blocks (spaeter: Shared Library).
def withNexusPip(Closure body) {
    if (!params.USE_NEXUS_PYPI) {
        body()
        return
    }
    withCredentials([usernamePassword(credentialsId: 'nexus-publisher',
            usernameVariable: 'PIP_USER_NAME', passwordVariable: 'PIP_PASS')]) {
        // Lab-Passwoerter sind hexadezimal und brauchen keine URL-Kodierung.
        sh '''
            set +x
            umask 077
            printf '[global]\\nindex-url = http://%s:%s@nexus:8081/repository/pypi-proxy/simple\\n' \
                "$PIP_USER_NAME" "$PIP_PASS" > .venv/pip.conf
        '''
        try {
            withEnv(['PIP_TRUSTED_HOST=nexus', "PIP_CONFIG_FILE=${env.WORKSPACE}/.venv/pip.conf"]) {
                body()
            }
        } finally {
            sh 'rm -f .venv/pip.conf'
        }
    }
}

def deploy(String target) {
    withCredentials([
        usernamePassword(credentialsId: 'nexus-reader',
            usernameVariable: 'NEXUS_USER', passwordVariable: 'NEXUS_PASSWORD'),
        sshUserPrivateKey(credentialsId: 'deploy-ssh',
            keyFileVariable: 'SSH_KEY', usernameVariable: 'SSH_USER')
    ]) {
        withEnv(["TARGET=${target}"]) {
            sh '''
                cd ansible
                ansible-playbook -i inventories/lab/hosts.yml playbooks/deploy.yml \
                    --private-key "$SSH_KEY" -u "$SSH_USER" \
                    -e target="$TARGET" -e app_version="$RELEASE" \
                    -e force_unhealthy="${SIMULATE_FAILURE:-false}"
            '''
        }
    }
}
