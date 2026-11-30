# Installation du repo Helm
helm repo add argo https://argoproj.github.io/argo-helm
helm repo update

# Trouver la dernière version du chart ArgoCD 
helm search repo argo/argo-cd --versions
helm search repo argo/argo-cd --versions | head -n 5

# Version du chart choisie : 10.20.0

helm install argocd argo/argo-cd \
  --namespace argocd \
  --create-namespace \
  --version 10.20.0 \
  --set server.service.type=ClusterIP
