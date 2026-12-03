locals {
  vip_ip = cidrhost(var.nodes_cidr, 10)
}

resource "openstack_compute_keypair_v2" "admin" {
  name       = "${var.prefix}-key"
  public_key = file(pathexpand(var.ssh_public_key_path))
}

resource "openstack_compute_servergroup_v2" "cp" {
  name     = "${var.prefix}-cp"
  policies = ["soft-anti-affinity"]
}

resource "openstack_compute_servergroup_v2" "worker" {
  name     = "${var.prefix}-worker"
  policies = ["soft-anti-affinity"]
}

resource "openstack_compute_instance_v2" "cp" {
  count       = var.controlplane_count
  name        = "${var.prefix}-cp-${count.index + 1}"
  image_id    = var.image_id
  flavor_name = var.cp_flavor
  key_pair    = openstack_compute_keypair_v2.admin.name
  user_data   = "#cloud-config\n${yamlencode({ ssh_authorized_keys = var.team_ssh_keys })}"
  network {
    port = openstack_networking_port_v2.cp[count.index].id
  }
  scheduler_hints {
    group = openstack_compute_servergroup_v2.cp.id
  }
}

resource "openstack_compute_instance_v2" "worker" {
  count       = var.worker_count
  name        = "${var.prefix}-worker-${count.index + 1}"
  image_id    = var.image_id
  flavor_name = var.worker_flavor
  key_pair    = openstack_compute_keypair_v2.admin.name
  user_data   = "#cloud-config\n${yamlencode({ ssh_authorized_keys = var.team_ssh_keys })}"
  network {
    port = openstack_networking_port_v2.worker[count.index].id
  }
  scheduler_hints {
    group = openstack_compute_servergroup_v2.worker.id
  }
}




