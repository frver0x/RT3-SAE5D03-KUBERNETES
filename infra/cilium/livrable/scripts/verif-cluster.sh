#!/usr/bin/env bash
# verif-cluster.sh – Vérifie le cluster et Cilium (à lancer sur cp1, en cloud-user)
# Usage : ./verif-cluster.sh          (vérifications rapides)
#         ./verif-cluster.sh --test   (+ test de connectivité entre les nœuds, ~5 min)
set -u

ok()  { echo -e "  \033[32m✔\033[0m $*"; }
ko()  { echo -e "  \033[31m✘\033[0m $*"; FAIL=1; }
FAIL=0

# CLI cilium si absent
if ! command -v cilium >/dev/null; then
  echo "Installation du CLI cilium..."
  V=$(curl -s https://raw.githubusercontent.com/cilium/cilium-cli/main/stable.txt)
  curl -sL --fail --remote-name-all https://github.com/cilium/cilium-cli/releases/download/${V}/cilium-linux-amd64.tar.gz{,.sha256sum}
  sha256sum --check --quiet cilium-linux-amd64.tar.gz.sha256sum
  sudo tar xzfC cilium-linux-amd64.tar.gz /usr/local/bin && rm -f cilium-linux-amd64.tar.gz*
fi

echo "== Vérifications =="

NOT_READY=$(kubectl get nodes --no-headers | grep -vc " Ready ")
[[ $NOT_READY -eq 0 ]] && ok "Nœuds : tous Ready ($(kubectl get nodes --no-headers | wc -l))" || ko "Nœuds : $NOT_READY pas Ready"

kubectl get nodes -o jsonpath='{range .items[*]}{.spec.podCIDR}{"\n"}{end}' | grep -qv '^172\.20\.' \
  && ko "Plages de pods hors de 172.20.0.0/16" || ok "Plages de pods dans 172.20.0.0/16"

kubectl get ds -n kube-system kube-proxy >/dev/null 2>&1 && ko "kube-proxy présent" || ok "kube-proxy absent"

kubectl -n kube-system exec ds/cilium -c cilium-agent -- cilium-dbg status 2>/dev/null | grep -q "KubeProxyReplacement:\s*True" \
  && ok "Cilium remplace kube-proxy" || ko "KubeProxyReplacement pas actif"

cilium status --wait --wait-duration 2m >/dev/null 2>&1 && ok "cilium status : OK" || ko "cilium status : erreur (lancer 'cilium status')"

[[ "$(kubectl get gatewayclass cilium -o jsonpath='{.status.conditions[?(@.type=="Accepted")].status}' 2>/dev/null)" == "True" ]] \
  && ok "GatewayClass cilium acceptée" || ko "GatewayClass cilium absente ou non acceptée"

kubectl cluster-info 2>/dev/null | grep -q "192.168.50.10:6443" && ok "API joignable par la VIP 192.168.50.10" || ko "API pas joignable par la VIP"

MTU=$(ip route | grep cilium_host | grep -o "mtu [0-9]*" | sort -u | awk '{print $2}' | head -1)
[[ -n "$MTU" ]] && ok "MTU des pods : $MTU" || ko "MTU Cilium introuvable"

# Test de connectivité (optionnel)
if [[ "${1:-}" == "--test" ]]; then
  echo "== Test de connectivité entre les nœuds (quelques minutes) =="
  CP=$(kubectl get nodes -l node-role.kubernetes.io/control-plane -o jsonpath="{.items[0].metadata.name}")
  kubectl taint nodes ${CP} node-role.kubernetes.io/control-plane:NoSchedule- >/dev/null
  cilium connectivity test --test no-policies,no-policies-extra,client-ingress,all-ingress-deny,all-egress-deny,pod-to-pod-no-frag 2>&1 | tail -3
  [[ ${PIPESTATUS[0]} -eq 0 ]] || FAIL=1
  kubectl taint nodes ${CP} node-role.kubernetes.io/control-plane:NoSchedule >/dev/null
  kubectl delete ns cilium-test-1 cilium-test-ccnp1 cilium-test-ccnp2 --ignore-not-found >/dev/null
fi

echo
[[ $FAIL -eq 0 ]] && echo -e "\033[32mTout est bon.\033[0m" || echo -e "\033[31mAu moins une vérification a échoué.\033[0m"
exit $FAIL
