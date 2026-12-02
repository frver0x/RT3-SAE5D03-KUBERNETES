output "s3_ip_privee" {
  value = openstack_networking_port_v2.s3.all_fixed_ips[0]
}

output "s3_ip_flottante" {
  value = openstack_networking_floatingip_v2.s3.address
}

output "dns_ip_privee" {
  value = openstack_networking_port_v2.dns.all_fixed_ips[0]
}

output "dns_ip_flottante" {
  value = openstack_networking_floatingip_v2.dns.address
}
