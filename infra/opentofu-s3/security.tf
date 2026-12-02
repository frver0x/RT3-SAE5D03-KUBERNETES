resource "openstack_networking_secgroup_v2" "s3" {
  name = "${var.prefix}-secgroup"
}

resource "openstack_networking_secgroup_rule_v2" "icmp" {
  direction         = "ingress"
  ethertype         = "IPv4"
  protocol          = "icmp"
  remote_ip_prefix  = var.admin_cidr
  security_group_id = openstack_networking_secgroup_v2.s3.id
}

resource "openstack_networking_secgroup_rule_v2" "tcp" {
  for_each          = toset(["22", "9000", "9001"])
  direction         = "ingress"
  ethertype         = "IPv4"
  protocol          = "tcp"
  port_range_min    = tonumber(each.value)
  port_range_max    = tonumber(each.value)
  remote_ip_prefix  = var.admin_cidr
  security_group_id = openstack_networking_secgroup_v2.s3.id
}
