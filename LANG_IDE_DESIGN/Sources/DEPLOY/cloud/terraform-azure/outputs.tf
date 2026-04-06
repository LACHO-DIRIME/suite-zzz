
# Terraform outputs for LANG_DESIGN_IDE
# Generated at: 2026-03-24T22:27:24.637484


output "resource_group_id" {
  description = "resource_group_id"
  value       = ${azurerm_resource_group.main.id}
}

output "virtual_network_id" {
  description = "virtual_network_id"
  value       = ${azurerm_virtual_network.main.id}
}

output "subnet_ids" {
  description = "subnet_ids"
  value       = ${azurerm_subnet.subnet[*].id}
}

output "vm_public_ips" {
  description = "vm_public_ips"
  value       = ${azurerm_linux_virtual_machine.vm[*].public_ip_address}
}

output "load_balancer_ip" {
  description = "load_balancer_ip"
  value       = ${azurerm_lb.main.frontend_ip_address}
}
