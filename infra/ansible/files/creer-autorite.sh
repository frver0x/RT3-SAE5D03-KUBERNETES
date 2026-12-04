#!/usr/bin/env bash
# Crée l'autorité interne Koy UNE SEULE FOIS (ADR-0027), HORS du dépôt Git.
# À lancer sur la machine qui exécute Ansible. Rien de ce script ne va sur GitHub.
set -euo pipefail
DIR="$HOME/.koy-ca"
mkdir -p "$DIR" && chmod 700 "$DIR" && cd "$DIR"
[[ -e koy-ca.key ]] && { echo "$DIR/koy-ca.key existe déjà : autorité déjà créée, rien à faire."; exit 1; }

openssl ecparam -name prime256v1 -genkey -noout -out koy-ca.key
openssl req -x509 -new -key koy-ca.key -sha256 -days 3650 \
  -subj "/O=Kubenstein Inc/CN=Koy Root CA" \
  -addext "basicConstraints=critical,CA:TRUE" \
  -addext "keyUsage=critical,keyCertSign,cRLSign" \
  -out koy-ca.crt
chmod 600 koy-ca.key koy-ca.crt

openssl x509 -in koy-ca.crt -noout -subject -enddate
echo "OK : autorité créée dans $DIR (rien à committer)."
echo "Faire une copie hors ligne de $DIR sur deux supports chiffrés."
