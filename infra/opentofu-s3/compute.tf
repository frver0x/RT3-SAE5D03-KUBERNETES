resource "openstack_compute_keypair_v2" "admin" {
  name       = "${var.prefix}-key"
  public_key = file(pathexpand(var.ssh_public_key_path))
}

resource "openstack_networking_port_v2" "s3" {
  name               = "${var.prefix}-vm"
  network_id         = openstack_networking_network_v2.s3.id
  security_group_ids = [openstack_networking_secgroup_v2.s3.id]
  fixed_ip {
    subnet_id  = openstack_networking_subnet_v2.s3.id
    ip_address = cidrhost(var.s3_cidr, 10)
  }
}

resource "openstack_compute_instance_v2" "s3" {
  name        = "${var.prefix}-vm"
  image_id    = var.image_id
  flavor_name = var.s3_flavor
  key_pair    = openstack_compute_keypair_v2.admin.name
  user_data   = "#cloud-config\n${yamlencode({ ssh_authorized_keys = var.team_ssh_keys })}"
  network {
    port = openstack_networking_port_v2.s3.id
  }
}

resource "openstack_blockstorage_volume_v3" "data" {
  name = "${var.prefix}-data"
  size = var.s3_disk_size
}

resource "openstack_compute_volume_attach_v2" "data" {
  instance_id = openstack_compute_instance_v2.s3.id
  volume_id   = openstack_blockstorage_volume_v3.data.id
}

resource "openstack_networking_floatingip_v2" "s3" {
  pool       = data.openstack_networking_network_v2.external.name
  port_id    = openstack_networking_port_v2.s3.id
  depends_on = [openstack_networking_router_interface_v2.s3]
}
