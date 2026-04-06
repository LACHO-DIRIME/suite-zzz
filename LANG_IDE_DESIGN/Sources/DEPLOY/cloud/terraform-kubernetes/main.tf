
# Terraform configuration for LANG_DESIGN_IDE
# Generated at: 2026-03-24T22:27:24.638250

terraform {
  required_version = ">= 1.0"
  required_providers {
    {
      "kubernetes": {
            "config_path": "~/.kube/config",
            "config_context": "default"
      }
}
  }
}


# CLUSTER Resources

resource "cluster" "resource" {
{
    "kubernetes_cluster": {
        "main": {
            "name": "lang-ide-cluster",
            "location": "us-west-2",
            "node_count": 3,
            "node_size": "t3.medium",
            "kubernetes_version": "1.21",
            "tags": {
                "Environment": "Production"
            }
        }
    }
}
}

# NODE_POOLS Resources

resource "node_pools" "resource" {
{
    "kubernetes_node_pool": {
        "main": {
            "name": "lang-ide-node-pool",
            "cluster_name": "${kubernetes_cluster.main.name}",
            "node_count": 3,
            "node_size": "t3.medium",
            "kubernetes_version": "1.21",
            "tags": {
                "Environment": "Production"
            }
        }
    }
}
}

# NAMESPACE Resources

resource "namespace" "resource" {
{
    "kubernetes_namespace": {
        "main": {
            "metadata": {
                "name": "lang-ide",
                "labels": {
                    "Environment": "Production"
                }
            }
        }
    }
}
}

# RBAC Resources

resource "rbac" "resource" {
{
    "kubernetes_service_account": {
        "main": {
            "metadata": {
                "name": "lang-ide-sa",
                "namespace": "${kubernetes_namespace.main.metadata[0].name}"
            }
        }
    },
    "kubernetes_role": {
        "main": {
            "metadata": {
                "name": "lang-ide-role",
                "namespace": "${kubernetes_namespace.main.metadata[0].name}"
            },
            "rules": [
                {
                    "apiGroups": [
                        ""
                    ],
                    "resources": [
                        "pods",
                        "services"
                    ],
                    "verbs": [
                        "get",
                        "list",
                        "watch"
                    ]
                }
            ]
        }
    },
    "kubernetes_role_binding": {
        "main": {
            "metadata": {
                "name": "lang-ide-binding",
                "namespace": "${kubernetes_namespace.main.metadata[0].name}"
            },
            "subjects": [
                {
                    "kind": "ServiceAccount",
                    "name": "lang-ide-sa",
                    "namespace": "lang-ide"
                }
            ],
            "role_ref": {
                "name": "${kubernetes_role.main.metadata[0].name}",
                "kind": "Role",
                "api_group": "rbac.authorization.k8s.io"
            }
        }
    }
}
}
