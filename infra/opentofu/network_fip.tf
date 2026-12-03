resource "openstack_networking_floatingip_v2" "vip" {
  pool       = data.openstack_networking_network_v2.external.name
  port_id    = openstack_networking_port_v2.vip.id
  depends_on = [openstack_networking_router_interface_v2.nodes]
}

resource "openstack_networking_floatingip_v2" "cp" {
  count      = var.controlplane_count
  pool       = data.openstack_networking_network_v2.external.name
  port_id    = openstack_networking_port_v2.cp[count.index].id
  depends_on = [openstack_networking_router_interface_v2.nodes]
}

resource "openstack_networking_floatingip_v2" "worker" {
  count      = var.worker_count
  pool       = data.openstack_networking_network_v2.external.name
  port_id    = openstack_networking_port_v2.worker[count.index].id
  depends_on = [openstack_networking_router_interface_v2.nodes]
}

resource "openstack_networking_floatingip_v2" "vip-argocd" {
  pool       = data.openstack_networking_network_v2.external.name
  port_id    = openstack_networking_port_v2.vip-argocd.id
  depends_on = [openstack_networking_router_interface_v2.nodes]
}
