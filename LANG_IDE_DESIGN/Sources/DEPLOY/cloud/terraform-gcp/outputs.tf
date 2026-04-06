
# Terraform outputs for LANG_DESIGN_IDE
# Generated at: 2026-03-24T22:27:24.638066


output "network_id" {
  description = "network_id"
  value       = ${google_compute_network.main.id}
}

output "subnetwork_ids" {
  description = "subnetwork_ids"
  value       = ${google_compute_subnetwork.subnet[*].id}
}

output "instance_ips" {
  description = "instance_ips"
  value       = ${google_compute_instance.vm[*].network_interface.0.access_config.0.nat_ip}
}

output "load_balancer_ip" {
  description = "load_balancer_ip"
  value       = ${google_compute_forwarding_rule.main.ip_address}
}
