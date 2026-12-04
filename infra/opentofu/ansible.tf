locals {
  ansible_common_vars = {
    ansible_user                 = "cloud-user"
    ansible_ssh_private_key_file = abspath(var.ssh_priv_key)
    ansible_ssh_common_args      = "-o StrictHostKeyChecking=no"
  }

  control_planes = {
    for i in range(var.controlplane_count) : "${var.prefix}-cp-${i + 1}" => merge(local.ansible_common_vars, {
      ansible_host = openstack_networking_floatingip_v2.cp[i].address
      private_ip   = openstack_networking_port_v2.cp[i].all_fixed_ips[0]
    })
  }

  workers = {
    for i in range(var.worker_count) : "${var.prefix}-worker-${i + 1}" => merge(local.ansible_common_vars, {
      ansible_host = openstack_networking_floatingip_v2.worker[i].address
      private_ip   = openstack_networking_port_v2.worker[i].all_fixed_ips[0]
    })
  }

  k8s_cluster_vars = {
    k8s_version            = var.k8s_version
    crio_version           = var.crio_version

    private_vip            = local.vip_ip
    public_vip             = openstack_networking_floatingip_v2.vip.address
    gateway_public_ip      = openstack_networking_floatingip_v2.vip-argocd.address # lu par dns.yaml
    pod_cidr               = var.pod_cidr
    service_cidr           = var.service_cidr

    kube_config_path   = var.kube_config_path
    kube_proxy_replacement = var.kube_proxy_replacement

    metallb_cidr       = var.metallb_cidr
    metallb_gateway_ip = var.vip-argocd
    metallb_pool_range = "${cidrhost(var.metallb_cidr, 2)}-${cidrhost(var.metallb_cidr, 15)}" # .226-.239
    metallb_test_ip    = var.vip-argocd # 
    metallb_version    = var.metallb_version
    metallb_dir        = var.metallb_dir

    argocd_chart_version = var.argocd_chart_version
    argocd_values_path    = var.argocd_values_path

    gateway_api_version = var.gateway_api_version
    cilium_version      = var.cilium_version
    cilium_operator_replicas = var.cilium_operator_replicas
    cilium_values_path  = var.cilium_values_path
  }
}

resource "ansible_group" "k8s_cluster" {
  name      = "k8s_cluster"
  children  = [ansible_group.kube_cp.name, ansible_group.kube_worker.name]
  variables = local.k8s_cluster_vars
}

resource "ansible_group" "kube_cp" {
  name = "kube_controlplane"
}

resource "ansible_group" "kube_worker" {
  name = "kube_worker"
}

resource "ansible_host" "control_planes" {
  for_each  = local.control_planes
  name      = each.key
  groups    = [ansible_group.kube_cp.name]
  variables = each.value
}

resource "ansible_host" "workers" {
  for_each  = local.workers
  name      = each.key
  groups    = [ansible_group.kube_worker.name]
  variables = each.value
}

# Inventaire statique, écrit pendant l'apply : le state n'est pas encore
# enregistré sur disque à ce moment-là, donc l'inventaire dynamique serait vide.

resource "local_file" "ansible_inventory" {
  filename        = "${path.module}/../ansible/inventory.tofu.yaml"
  file_permission = "0644"
  content = yamlencode({
    k8s_cluster = {
      vars = local.k8s_cluster_vars
      children = {
        kube_controlplane = { hosts = local.control_planes }
        kube_worker       = { hosts = local.workers }
      }
    }
  })
}

resource "terraform_data" "ansible" {
  triggers_replace = [
    local_file.ansible_inventory.content,
    sha256(join("", [for f in sort(fileset("${path.module}/../ansible", "{*.yaml,templates/*.j2}")) :
    filesha256("${path.module}/../ansible/${f}") if f != "inventory.tofu.yaml"])),
  ]

  depends_on = [openstack_compute_volume_attach_v2.ceph, openstack_networking_floatingip_v2.vip]

  provisioner "local-exec" {
    working_dir = "${path.module}/../ansible"
    command     = "ansible-playbook -i inventory.tofu.yaml site.yaml"
  }
}
