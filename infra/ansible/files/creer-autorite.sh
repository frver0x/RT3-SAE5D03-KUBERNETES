#!/usr/bin/env bash
# Crée l'autorité interne Koy UNE SEULE FOIS (ADR-0027), puis chiffre sa clé avec ansible-vault (ADR-0024).
# À lancer dans infra/ansible/files/. Ne jamais relancer si koy-ca.key existe déjà.
set -euo pipefail
cd "$(dirname "$0")"
[[ -e koy-ca.key ]] && { echo "koy-ca.key existe déjà : autorité déjà créée, rien à faire."; exit 1; }

openssl ecparam -name prime256v1 -genkey -noout -out koy-ca.key
openssl req -x509 -new -key koy-ca.key -sha256 -days 3650 \
  -subj "/O=Kubenstein Inc/CN=Koy Root CA" \
  -addext "basicConstraints=critical,CA:TRUE" \
  -addext "keyUsage=critical,keyCertSign,cRLSign" \
  -out koy-ca.crt

ansible-vault encrypt koy-ca.key
openssl x509 -in koy-ca.crt -noout -subject -enddate
echo "OK : koy-ca.crt (public) et koy-ca.key (chiffrée) prêts à committer."
echo "Faire une copie hors ligne de koy-ca.key (chiffrée) sur deux supports."
