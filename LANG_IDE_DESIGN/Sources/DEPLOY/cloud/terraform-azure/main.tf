
# Terraform configuration for LANG_DESIGN_IDE
# Generated at: 2026-03-24T22:27:24.637154

terraform {
  required_version = ">= 1.0"
  required_providers {
    {
      "azurerm": {
            "features": {},
            "subscription_id": "",
            "tenant_id": "",
            "client_id": "",
            "client_secret": ""
      }
}
  }
}


# RESOURCE_GROUP Resources

resource "resource_group" "resource" {
{
    "azurerm_resource_group": {
        "main": {
            "name": "lang-ide-rg",
            "location": "West US",
            "tags": {
                "Environment": "Production"
            }
        }
    }
}
}

# VIRTUAL_NETWORK Resources

resource "virtual_network" "resource" {
{
    "azurerm_virtual_network": {
        "main": {
            "name": "lang-ide-vnet",
            "address_space": [
                "10.0.0.0/16"
            ],
            "location": "West US",
            "resource_group_name": "${azurerm_resource_group.main.name}",
            "tags": {
                "Environment": "Production"
            }
        }
    }
}
}

# SUBNETS Resources

resource "subnets" "resource" {
{
    "azurerm_subnet": {
        "frontend": {
            "name": "lang-ide-frontend-subnet",
            "resource_group_name": "${azurerm_resource_group.main.name}",
            "virtual_network_name": "${azurerm_virtual_network.main.name}",
            "address_prefixes": [
                "10.0.1.0/24"
            ],
            "tags": {
                "Environment": "Production"
            }
        },
        "backend": {
            "name": "lang-ide-backend-subnet",
            "resource_group_name": "${azurerm_resource_group.main.name}",
            "virtual_network_name": "${azurerm_virtual_network.main.name}",
            "address_prefixes": [
                "10.0.2.0/24"
            ],
            "tags": {
                "Environment": "Production"
            }
        }
    }
}
}

# NETWORK_SECURITY_GROUPS Resources

resource "network_security_groups" "resource" {
{
    "azurerm_network_security_group": {
        "main": {
            "name": "lang-ide-nsg",
            "location": "West US",
            "resource_group_name": "${azurerm_resource_group.main.name}",
            "tags": {
                "Environment": "Production"
            },
            "security_rule": [
                {
                    "name": "allow_http",
                    "priority": 100,
                    "direction": "Inbound",
                    "access": "Allow",
                    "protocol": "Tcp",
                    "source_port_range": "*",
                    "destination_port_range": "80",
                    "source_address_prefix": "*",
                    "destination_address_prefix": "*"
                },
                {
                    "name": "allow_https",
                    "priority": 110,
                    "direction": "Inbound",
                    "access": "Allow",
                    "protocol": "Tcp",
                    "source_port_range": "*",
                    "destination_port_range": "443",
                    "source_address_prefix": "*",
                    "destination_address_prefix": "*"
                }
            ]
        }
    }
}
}

# VIRTUAL_MACHINES Resources

resource "virtual_machines" "resource" {
{
    "azurerm_linux_virtual_machine": {
        "main": {
            "name": "lang-ide-vm",
            "location": "West US",
            "resource_group_name": "${azurerm_resource_group.main.name}",
            "network_interface_ids": [
                "${azurerm_network_interface.main.id}"
            ],
            "size": "Standard_B1s",
            "admin_username": "azureuser",
            "admin_password": "Password123!",
            "disable_password_authentication": false,
            "custom_data": "#!/bin/bash\necho 'Hello from Terraform' > /var/www/html/index.html\n",
            "tags": {
                "Environment": "Production"
            }
        }
    }
}
}

# LOAD_BALANCER Resources

resource "load_balancer" "resource" {
{
    "azurerm_lb": {
        "main": {
            "name": "lang-ide-lb",
            "location": "West US",
            "resource_group_name": "${azurerm_resource_group.main.name}",
            "frontend_ip_configuration": [
                {
                    "name": "lang-ide-lb-frontend",
                    "public_ip_address_id": "${azurerm_public_ip.main.id}"
                }
            ],
            "tags": {
                "Environment": "Production"
            }
        }
    }
}
}

# SQL_DATABASE Resources

resource "sql_database" "resource" {
{
    "azurerm_mssql_server": {
        "main": {
            "name": "lang-ide-sql",
            "location": "West US",
            "resource_group_name": "${azurerm_resource_group.main.name}",
            "version": "12.0",
            "administrator_login": "sqladmin",
            "administrator_password": "Password123!",
            "tags": {
                "Environment": "Production"
            }
        }
    }
}
}

# STORAGE_ACCOUNT Resources

resource "storage_account" "resource" {
{
    "azurerm_storage_account": {
        "main": {
            "name": "lang-idestorage",
            "location": "West US",
            "resource_group_name": "${azurerm_resource_group.main.name}",
            "account_tier": "Standard",
            "account_replication_type": "LRS",
            "tags": {
                "Environment": "Production"
            }
        }
    }
}
}
