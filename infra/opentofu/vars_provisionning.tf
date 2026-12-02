# Variable utilisée pour le préfixe des ressources dans OpenStack.

variable "prefix" {
  type    = string
  default = "k8s"
}

# Nombre de machine virtuelle type controlplane à provisionner dans OpenStack.

variable "controlplane_count" {
  type    = number
  default = 1
}

# Nombre de machine virtuelle type worker à provisionner dans OpenStack.

variable "worker_count" {
  type    = number
  default = 1
}

# Nom de l'image à utiliser pour les machines virtuelles dans OpenStack.

variable "image_name" {
  type    = string
default = "CentOS Stream 10"
}

# ID de l'image à utiliser pour les images virtuelles dans OpenStack.

variable "image_id" {
  type    = string
  default = "ad08bde3-13e7-4299-9624-0f9718bfce3d"
}

# Différents garabarits à utiliser pour les machines virtuelles dans OpenStack.

variable "cp_flavor" {
  type    = string
  default = "m1.medium"
}


variable "worker_flavor" {
  type    = string
  default = "k8s.worker"
}

# Taille du disque à provisionner pour les machines virtuelles dans OpenStack.

variable "ceph_disk_size" {
  type    = number
  default = 100
}

