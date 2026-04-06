
# Terraform variables for LANG_DESIGN_IDE
# Generated at: 2026-03-24T22:27:24.638771

variable "region" {
  description = "AWS region"
  type        = string
  default     = "us-west-2"
}

variable "environment" {
  description = "Environment name"
  type        = string
  default     = "production"
}

variable "project_name" {
  description = "Project name prefix"
  type        = string
  default     = "lang-ide"
}

variable "tags" {
  description = "Common tags for all resources"
  type        = map(string)
  default     = {
    Environment = "production"
    Project     = "lang-ide"
    ManagedBy   = "terraform"
  }
}
