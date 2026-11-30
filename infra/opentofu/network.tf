data "openstack_networking_network_v2" "external" {
  name = "external"
}

resource "openstack_networking_network_v2" "nodes" {
  name = "${var.prefix}-net"
}

resource "openstack_networking_subnet_v2" "nodes" {
  name            = "${var.prefix}-subnet"
  network_id      = openstack_networking_network_v2.nodes.id
  cidr            = var.nodes_cidr
  gateway_ip      = cidrhost(var.nodes_cidr, 1)
  dns_nameservers = var.dns_servers

  allocation_pool {
    start = cidrhost(var.nodes_cidr, 100)
    end   = cidrhost(var.nodes_cidr, 199)
  }
}

resource "openstack_networking_router_v2" "nodes" {
  name                = "${var.prefix}-router"
  external_network_id = data.openstack_networking_network_v2.external.id
}

resource "openstack_networking_router_interface_v2" "nodes" {
  router_id = openstack_networking_router_v2.nodes.id
  subnet_id = openstack_networking_subnet_v2.nodes.id
}

# Réseau de réplication de Ceph (ADR-0028).
# Isolé : pas de passerelle et pas branché sur le routeur.

resource "openstack_networking_network_v2" "ceph_cluster" {
  name = "ceph-cluster-net"
}

resource "openstack_networking_subnet_v2" "ceph_cluster" {
  name       = "ceph-cluster-subnet"
  network_id = openstack_networking_network_v2.ceph_cluster.id
  cidr       = var.ceph_cluster_cidr
  no_gateway = true
}
