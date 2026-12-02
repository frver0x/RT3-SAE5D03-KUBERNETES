variable "prefix" {
  type    = string
  default = "s3"
}

variable "image_id" {
  type    = string
  default = "ad08bde3-13e7-4299-9624-0f9718bfce3d"
}

variable "s3_flavor" {
  type    = string
  default = "m1.medium"
}

variable "dns_flavor" {
  type    = string
  default = "m1.medium"
}

variable "s3_disk_size" {
  type    = number
  default = 200
}

variable "s3_cidr" {
  type    = string
  default = "192.168.60.0/24"
}

variable "dns_servers" {
  type    = list(string)
  default = ["1.1.1.1"]
}

variable "admin_cidr" {
  type    = string
  default = "10.202.0.0/16"
}

variable "ssh_public_key_path" {
  type    = string
  default = "../opentofu/ssh-key/id_ed25519.pub"
}

variable "team_ssh_keys" {
  type = list(string)
  default = [
    "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIIdz3vZT6BhubnPPB1pFknPREwaz9FflHRZFJAaVN2zW pierre",
    "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIFTDmkqPgvSsQrBRflhz1mKDCFB3lvISvnS08GWysdIJ valentin",
    "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIFTgPz4a4ShNzOuXMFbJlRTZZ/a0MEdY7ALwzwSyniE8 alexandre",
    "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIPpdw5ePMtZHnVAJoroVKkn0Xq/geIUxcEkvSqaLqnlf romain"
  ]
}
