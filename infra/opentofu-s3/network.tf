data "openstack_networking_network_v2" "external" {
  name = "external"
}

resource "openstack_networking_network_v2" "s3" {
  name = "${var.prefix}-net"
}

resource "openstack_networking_subnet_v2" "s3" {
  name            = "${var.prefix}-subnet"
  network_id      = openstack_networking_network_v2.s3.id
  cidr            = var.s3_cidr
  gateway_ip      = cidrhost(var.s3_cidr, 1)
  dns_nameservers = var.dns_servers
}

resource "openstack_networking_router_v2" "s3" {
  name                = "${var.prefix}-router"
  external_network_id = data.openstack_networking_network_v2.external.id
}

resource "openstack_networking_router_interface_v2" "s3" {
  router_id = openstack_networking_router_v2.s3.id
  subnet_id = openstack_networking_subnet_v2.s3.id
}
