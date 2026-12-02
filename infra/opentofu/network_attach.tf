resource "openstack_compute_interface_attach_v2" "worker_ceph" {
  count       = var.worker_count
  instance_id = openstack_compute_instance_v2.worker[count.index].id
  port_id     = openstack_networking_port_v2.worker_ceph[count.index].id
}
