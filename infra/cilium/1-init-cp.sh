#!/usr/bin/env bash
# 1-init-cp.sh – Init du cluster sur cp1 (VIP, plan d'adressage, sans kube-proxy)
# Usage : sudo ./1-init-cp.sh
set -euo pipefail

VIP=192.168.50.10
INTERFACE=ens3
KUBE_VIP_VERSION=v1.3.2
K8S_VERSION=v1.37.3
USER_NAME=cloud-user

# 1. Config kubeadm
cat > /etc/kubernetes/kubeadm-config.yaml <<CONF
apiVersion: kubeadm.k8s.io/v1beta4
kind: ClusterConfiguration
kubernetesVersion: ${K8S_VERSION}
controlPlaneEndpoint: "${VIP}:6443"
networking:
  podSubnet: "172.20.0.0/16"
  serviceSubnet: "172.21.0.0/16"
apiServer:
  certSANs: ["${VIP}"]
CONF

# 2. kube-vip (en super-admin pendant l'init, obligatoire depuis K8s 1.29)
command -v podman >/dev/null || dnf -y install podman
mkdir -p /etc/kubernetes/manifests
podman run --rm --network host ghcr.io/kube-vip/kube-vip:${KUBE_VIP_VERSION} manifest pod \
  --interface ${INTERFACE} --address ${VIP} --controlplane --arp --leaderElection \
  > /etc/kubernetes/manifests/kube-vip.yaml
sed -i 's#path: /etc/kubernetes/admin.conf#path: /etc/kubernetes/super-admin.conf#' /etc/kubernetes/manifests/kube-vip.yaml

# 3. Init sans kube-proxy (Cilium le remplace)
kubeadm init --config /etc/kubernetes/kubeadm-config.yaml --upload-certs --skip-phases=addon/kube-proxy

# 4. kube-vip repasse sur admin.conf
sed -i 's#path: /etc/kubernetes/super-admin.conf#path: /etc/kubernetes/admin.conf#' /etc/kubernetes/manifests/kube-vip.yaml

# 5. Kubeconfig de l'utilisateur
mkdir -p /home/${USER_NAME}/.kube
cp -f /etc/kubernetes/admin.conf /home/${USER_NAME}/.kube/config
chown -R ${USER_NAME}: /home/${USER_NAME}/.kube

# 6. Commande de join pour les workers
sleep 15
echo -e "\n=== À lancer sur chaque worker (avec sudo) ==="
kubeadm token create --print-join-command
