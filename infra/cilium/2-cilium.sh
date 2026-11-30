#!/usr/bin/env bash
# 2-cilium.sh – Installation de Cilium (à lancer sur cp1 APRÈS le join des workers)
# Usage : ./2-cilium.sh   (en cloud-user, kubeconfig déjà en place)
set -euo pipefail

CILIUM_VERSION=1.20.5
GATEWAY_API_VERSION=v1.6.3
DIR=~/cilium

# 1. CRD Gateway API (avant Cilium)
mkdir -p ${DIR}/gateway-api-crds
BASE=https://raw.githubusercontent.com/kubernetes-sigs/gateway-api/${GATEWAY_API_VERSION}/config/crd/standard
for crd in gatewayclasses gateways httproutes referencegrants grpcroutes backendtlspolicies tlsroutes; do
  curl -sfL -o ${DIR}/gateway-api-crds/gateway.networking.k8s.io_${crd}.yaml ${BASE}/gateway.networking.k8s.io_${crd}.yaml
done
kubectl apply -f ${DIR}/gateway-api-crds/

# 2. values.yaml du projet
cat > ${DIR}/values.yaml <<VALUES
k8sServiceHost: 192.168.50.10
k8sServicePort: 6443
ipam:
  mode: kubernetes
routingMode: tunnel
tunnelProtocol: vxlan
kubeProxyReplacement: true
gatewayAPI:
  enabled: true
l2announcements:
  enabled: false
operator:
  replicas: 1
hubble:
  relay:
    enabled: true
  ui:
    enabled: true
VALUES

# 3. Installation
helm repo add cilium https://helm.cilium.io --force-update
helm upgrade --install cilium cilium/cilium --version ${CILIUM_VERSION} \
  --namespace kube-system -f ${DIR}/values.yaml

# 4. Vérification
kubectl wait --for=condition=Ready nodes --all --timeout=300s
kubectl get nodes -o custom-columns=NOEUD:.metadata.name,STATUS:.status.conditions[-1].type,PODCIDR:.spec.podCIDR
