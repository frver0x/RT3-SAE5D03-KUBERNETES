terraform {
  required_version = ">= 1.17.2"
  required_providers {
    openstack = {
      source  = "terraform-provider-openstack/openstack"
      version = "3.4.0"
    }
    ansible = {
      source  = "ansible/ansible"
      version = "1.5.2"
    }
    local = {
      source  = "hashicorp/local"
      version = "~> 2.5"
    }
  }
}
