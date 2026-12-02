resource "openstack_blockstorage_volume_v3" "ceph" {
  count = var.worker_count
  name  = "${var.prefix}-worker-${count.index + 1}-ceph"
  size  = var.ceph_disk_size
}

resource "openstack_compute_volume_attach_v2" "ceph" {
  count       = var.worker_count
  instance_id = openstack_compute_instance_v2.worker[count.index].id
  volume_id   = openstack_blockstorage_volume_v3.ceph[count.index].id
}
