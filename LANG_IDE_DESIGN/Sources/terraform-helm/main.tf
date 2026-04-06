
# Terraform configuration for LANG_DESIGN_IDE
# Generated at: 2026-03-24T22:27:24.638661

terraform {
  required_version = ">= 1.0"
  required_providers {
    {
      "helm": {
            "kubernetes": {
                  "config_path": "~/.kube/config",
                  "config_context": "default"
            }
      }
}
  }
}


# RELEASE Resources

resource "release" "resource" {
{
    "helm_release": {
        "main": {
            "name": "lang-ide",
            "repository": "https://charts.bitnami.com/bitnami",
            "chart": "nginx",
            "version": "13.2.0",
            "namespace": "default",
            "set": {},
            "values": [],
            "create_namespace": true,
            "dependency_update": true,
            "timeout": 300
        }
    }
}
}

# VALUES Resources

resource "values" "resource" {
{
    "helm_release": {
        "main": {
            "values": {},
            "set": {}
        }
    }
}
}
