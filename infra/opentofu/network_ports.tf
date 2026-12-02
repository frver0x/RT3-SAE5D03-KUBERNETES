resource "openstack_networking_port_v2" "worker" {
  count              = var.worker_count
  name               = "${var.prefix}-worker-${count.index + 1}"
  network_id         = openstack_networking_network_v2.nodes.id
  security_group_ids = [openstack_networking_secgroup_v2.k8s.id]
  fixed_ip {
    subnet_id  = openstack_networking_subnet_v2.nodes.id
    ip_address = cidrhost(var.nodes_cidr, 21 + count.index)
  }
  allowed_address_pairs {
    ip_address = var.metallb_cidr
  }
  allowed_address_pairs {
    ip_address = var.vip-argocd
  }
}

resource "openstack_networking_port_v2" "vip" {
  name               = "${var.prefix}-api-vip"
  network_id         = openstack_networking_network_v2.nodes.id
  security_group_ids = [openstack_networking_secgroup_v2.k8s.id]
  fixed_ip {
    subnet_id  = openstack_networking_subnet_v2.nodes.id
    ip_address = local.vip_ip
  }
}

resource "openstack_networking_port_v2" "cp" {
  count              = var.controlplane_count
  name               = "${var.prefix}-cp-${count.index + 1}"
  network_id         = openstack_networking_network_v2.nodes.id
  security_group_ids = [openstack_networking_secgroup_v2.k8s.id]
  fixed_ip {
    subnet_id  = openstack_networking_subnet_v2.nodes.id
    ip_address = cidrhost(var.nodes_cidr, 11 + count.index)
  }
  allowed_address_pairs {
    ip_address = local.vip_ip
  }
  allowed_address_pairs {
    ip_address = var.metallb_cidr
  }
  allowed_address_pairs {
    ip_address = var.vip-argocd
  }
}

resource "openstack_networking_port_v2" "vip-argocd" {
  name               = "vip-argocd"
  network_id         = openstack_networking_network_v2.nodes.id
  admin_state_up     = "true"
  security_group_ids = [openstack_networking_secgroup_v2.k8s.id]
  fixed_ip {
    subnet_id  = openstack_networking_subnet_v2.nodes.id
    ip_address = var.vip-argocd
  }
}


# Seconde carte des workers sur le réseau de réplication Ceph (ADR-0028).
# Workers en .21, .22, .23, comme sur le réseau des nœuds.

resource "openstack_networking_port_v2" "worker_ceph" {
  count              = var.worker_count
  name               = "${var.prefix}-worker-${count.index + 1}-ceph"
  network_id         = openstack_networking_network_v2.ceph_cluster.id
  security_group_ids = [openstack_networking_secgroup_v2.k8s.id]
  fixed_ip {
    subnet_id  = openstack_networking_subnet_v2.ceph_cluster.id
    ip_address = cidrhost(var.ceph_cluster_cidr, 21 + count.index)
  }
}
