
# Terraform outputs for LANG_DESIGN_IDE
# Generated at: 2026-03-24T22:27:24.638810


output "release_name" {
  description = "release_name"
  value       = ${helm_release.main.name}
}

output "release_namespace" {
  description = "release_namespace"
  value       = ${helm_release.main.namespace}
}

output "release_status" {
  description = "release_status"
  value       = ${helm_release.main.status}
}
