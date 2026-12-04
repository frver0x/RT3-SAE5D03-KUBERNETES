# Inventaire Ansible des VM hors cluster, lu par infra/ansible/dns.yaml
resource "local_file" "ansible_inventory" {
  filename        = "${path.module}/../ansible/inventory.s3.yaml"
  file_permission = "0644"
  content = yamlencode({
    all = {
      children = {
        dns = { hosts = { "dns-vm" = {
          ansible_host = openstack_networking_floatingip_v2.dns.address
          private_ip   = openstack_networking_port_v2.dns.all_fixed_ips[0]
          ansible_user = "cloud-user"
        } } }
        s3 = { hosts = { "s3-vm" = {
          ansible_host = openstack_networking_floatingip_v2.s3.address
          private_ip   = openstack_networking_port_v2.s3.all_fixed_ips[0]
          ansible_user = "cloud-user"
        } } }
      }
    }
  })
}
