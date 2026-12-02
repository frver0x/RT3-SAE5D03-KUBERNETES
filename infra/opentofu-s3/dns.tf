resource "openstack_networking_secgroup_v2" "dns" {
  name = "dns-secgroup"
}

resource "openstack_networking_secgroup_rule_v2" "dns_icmp" {
  direction         = "ingress"
  ethertype         = "IPv4"
  protocol          = "icmp"
  remote_ip_prefix  = var.admin_cidr
  security_group_id = openstack_networking_secgroup_v2.dns.id
}

resource "openstack_networking_secgroup_rule_v2" "dns_tcp" {
  for_each          = toset(["22", "53"])
  direction         = "ingress"
  ethertype         = "IPv4"
  protocol          = "tcp"
  port_range_min    = tonumber(each.value)
  port_range_max    = tonumber(each.value)
  remote_ip_prefix  = var.admin_cidr
  security_group_id = openstack_networking_secgroup_v2.dns.id
}

resource "openstack_networking_secgroup_rule_v2" "dns_udp" {
  direction         = "ingress"
  ethertype         = "IPv4"
  protocol          = "udp"
  port_range_min    = 53
  port_range_max    = 53
  remote_ip_prefix  = var.admin_cidr
  security_group_id = openstack_networking_secgroup_v2.dns.id
}

resource "openstack_networking_port_v2" "dns" {
  name               = "dns-vm"
  network_id         = openstack_networking_network_v2.s3.id
  security_group_ids = [openstack_networking_secgroup_v2.dns.id]
  fixed_ip {
    subnet_id  = openstack_networking_subnet_v2.s3.id
    ip_address = cidrhost(var.s3_cidr, 20)
  }
}

resource "openstack_compute_instance_v2" "dns" {
  name        = "dns-vm"
  image_id    = var.image_id
  flavor_name = var.dns_flavor
  key_pair    = openstack_compute_keypair_v2.admin.name
  user_data   = "#cloud-config\n${yamlencode({ ssh_authorized_keys = var.team_ssh_keys })}"
  network {
    port = openstack_networking_port_v2.dns.id
  }
}

resource "openstack_networking_floatingip_v2" "dns" {
  pool       = data.openstack_networking_network_v2.external.name
  port_id    = openstack_networking_port_v2.dns.id
  depends_on = [openstack_networking_router_interface_v2.s3]
}
