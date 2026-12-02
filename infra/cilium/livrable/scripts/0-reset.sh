#!/usr/bin/env bash
# 0-reset.sh – Remet un nœud à zéro (cp1 ET workers), sans casser CRI-O
# Usage : sudo ./0-reset.sh
set -euo pipefail
kubeadm reset -f
rm -f /etc/cni/net.d/*          # on vide le dossier, on ne le supprime pas
rm -rf /home/*/.kube
iptables -F && iptables -t nat -F && iptables -t mangle -F && iptables -X
systemctl restart crio
echo "Nœud remis à zéro."
