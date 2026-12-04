variable "k8s_version" {
  type    = string
  default = "v1.37"
}

variable "crio_version" {
  type    = string
  default = "v1.37"
}

variable "kube_proxy_replacement" {
  type    = bool
  default = true # Cilium remplace kube-proxy
}

# Clé SSH publique déposée dans la machine virtuelle pour la configuration initiale.


variable "ssh_public_key_path" {
  type    = string
  default = "./ssh-key/id_ed25519.pub"
}

# Clés SSH publiques des membres de l'équipe autorisés à se connecter aux machines virtuelles du cluster.

variable "team_ssh_keys" {
  type = list(string)
  default = [
    "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIIdz3vZT6BhubnPPB1pFknPREwaz9FflHRZFJAaVN2zW pierre@MacBook-M4.local",
    "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIFTDmkqPgvSsQrBRflhz1mKDCFB3lvISvnS08GWysdIJ ver0x@fedora",
    "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIFTgPz4a4ShNzOuXMFbJlRTZZ/a0MEdY7ALwzwSyniE8 jesuisunintelligent@gmail.com",
    "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIPpdw5ePMtZHnVAJoroVKkn0Xq/geIUxcEkvSqaLqnlf romain.castelli@etu.umontpellier.fr"
  ]
}

# Clé SSH privée utilisée par Ansible pour se connecter aux machines virtuelles du cluster.

variable "ssh_priv_key" {
  type    = string
  default = "./ssh-key/id_ed25519"
}

###########################################################################
########################### Services Kubernetes ###########################  
###########################################################################

variable "kube_config_path" {
  type    = string
  default = "/etc/kubernetes/admin.conf"
}

# 1. Cilium

variable "gateway_api_version" {
  type    = string
  default = "v1.6.3"
}

variable "cilium_version" {
  type    = string
  default = "v1.20.5"
}

variable "cilium_operator_replicas" {
  type    = number
  default = 1
}

variable "cilium_values_path" {
  type    = string
  default = "/etc/kubernetes/cilium-values.yaml"
}

# 2. MetalLB

variable "metallb_version" {
  type    = string
  default = "0.16.2"
}

variable "metallb_dir" {
  type    = string
  default = "/etc/kubernetes/metallb"
}

# 3. ArgoCD 

variable "argocd_chart_version" {
  type    = string
  default = "10.20.0" # ArgoCD v3.6.3
}

variable "argocd_values_path" {
  type    = string
  default = "/etc/kubernetes/argocd-values.yaml"
}