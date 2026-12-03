
# Subnet des machines virtuelles du cluster.

variable "nodes_cidr" {
  type    = string
  default = "192.168.50.0/24"
}

# Serveurs DNS distribués aux machines virtuelles du cluster.

variable "dns_servers" {
  type    = list(string)
  default = ["1.1.1.1","8.8.8.8","8.8.4.4","10.255.255.200"]
}

# Pool d'adresses de MetalLB compris dans le subnet des machines virtuelles du cluster.

variable "metallb_cidr" {
  type    = string
  default = "192.168.50.224/28"
}

# Adresse IP virtuelle pour ArgoCD (MetalLB).

variable "vip-argocd" {
  type    = string
  default = "192.168.50.225"
}

# Subnet dédié au stockage Ceph 

variable "ceph_cluster_cidr" {
  type    = string
  default = "192.168.52.0/24"
}

# Subnet d'administration (subnet salle B202)

variable "admin_cidr" {
  type    = string
  default = "10.202.0.0/16"
}

# Subnet pour les pods Kubernetes

variable "pod_cidr" {
  type    = string
  default = "172.20.0.0/16"
}

# Subnet pour les services Kubernetes

variable "service_cidr" {
  type    = string
  default = "172.21.0.0/16"
}

# VIP pour l'API du cluster Kubernetes

locals {
  kube_vip = cidrhost(var.nodes_cidr, 10) # Exemple : 192.168.50.10
}
