
# Terraform outputs for LANG_DESIGN_IDE
# Generated at: 2026-03-24T22:27:24.638484


output "cluster_endpoint" {
  description = "cluster_endpoint"
  value       = ${kubernetes_cluster.main.endpoint}
}

output "cluster_ca_certificate" {
  description = "cluster_ca_certificate"
  value       = ${kubernetes_cluster.main.certificate_authority.0.data}
}

output "client_certificate" {
  description = "client_certificate"
  value       = ${kubernetes_cluster.main.client_certificate.0.client_certificate}
}

output "client_key" {
  description = "client_key"
  value       = ${kubernetes_cluster.main.client_certificate.0.client_key}
}

output "cluster_name" {
  description = "cluster_name"
  value       = ${kubernetes_cluster.main.name}
}
