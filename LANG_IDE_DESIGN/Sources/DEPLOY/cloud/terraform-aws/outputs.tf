
# Terraform outputs for LANG_DESIGN_IDE
# Generated at: 2026-03-24T22:27:24.636936


output "vpc_id" {
  description = "vpc_id"
  value       = ${aws_vpc.main.id}
}

output "public_subnet_ids" {
  description = "public_subnet_ids"
  value       = ${aws_subnet.public[*].id}
}

output "private_subnet_ids" {
  description = "private_subnet_ids"
  value       = ${aws_subnet.private[*].id}
}

output "instance_public_ips" {
  description = "instance_public_ips"
  value       = ${aws_instance.web[*].public_ip}
}

output "load_balancer_dns" {
  description = "load_balancer_dns"
  value       = ${aws_lb.main.dns_name}
}
