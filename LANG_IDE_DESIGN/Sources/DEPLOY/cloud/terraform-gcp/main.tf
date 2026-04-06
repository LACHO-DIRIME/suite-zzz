
# Terraform configuration for LANG_DESIGN_IDE
# Generated at: 2026-03-24T22:27:24.637684

terraform {
  required_version = ">= 1.0"
  required_providers {
    {
      "google": {
            "project": "lang-ide-project",
            "region": "us-central1",
            "zone": "us-central1-a",
            "version": "~> 4.0"
      }
}
  }
}


# VPC Resources

resource "vpc" "resource" {
{
    "google_compute_network": {
        "main": {
            "name": "lang-ide-vpc",
            "auto_create_subnetworks": false,
            "routing_mode": "REGIONAL",
            "tags": {
                "environment": "production"
            }
        }
    }
}
}

# SUBNETWORKS Resources

resource "subnetworks" "resource" {
{
    "google_compute_subnetwork": {
        "main": {
            "name": "lang-ide-subnet",
            "ip_cidr_range": "10.0.0.0/24",
            "region": "us-central1",
            "network": "${google_compute_network.main.name}",
            "private_ip_google_access": true,
            "tags": {
                "environment": "production"
            }
        }
    }
}
}

# FIREWALL Resources

resource "firewall" "resource" {
{
    "google_compute_firewall": {
        "main": {
            "name": "lang-ide-firewall",
            "network": "${google_compute_network.main.name}",
            "allow": [
                {
                    "protocol": "tcp",
                    "ports": [
                        "80",
                        "443"
                    ],
                    "source_ranges": [
                        "0.0.0.0/0"
                    ]
                }
            ],
            "tags": {
                "environment": "production"
            }
        }
    }
}
}

# INSTANCES Resources

resource "instances" "resource" {
{
    "google_compute_instance": {
        "main": {
            "name": "lang-ide-vm",
            "machine_type": "e2-medium",
            "zone": "us-central1-a",
            "boot_disk": {
                "initialize_params": {
                    "image": "debian-cloud/debian-11"
                }
            },
            "network_interface": {
                "network": "${google_compute_network.main.name}",
                "subnetwork": "${google_compute_subnetwork.main.name}",
                "access_config": {
                    "type": "ONE_TO_ONE_NAT"
                }
            },
            "metadata_startup_script": "#!/bin/bash\necho 'Hello from Terraform' > /var/www/html/index.html\n",
            "tags": {
                "environment": "production"
            }
        }
    }
}
}

# LOAD_BALANCER Resources

resource "load_balancer" "resource" {
{
    "google_compute_forwarding_rule": {
        "main": {
            "name": "lang-ide-lb",
            "region": "us-central1",
            "target": "${google_compute_target_pool.main.self_link}",
            "port_range": "80",
            "tags": {
                "environment": "production"
            }
        }
    }
}
}

# SQL_INSTANCE Resources

resource "sql_instance" "resource" {
{
    "google_sql_database_instance": {
        "main": {
            "name": "lang-ide-sql",
            "region": "us-central1",
            "database_version": "POSTGRES_13",
            "settings": {
                "tier": "db-f1-micro",
                "ip_configuration": {
                    "ipv4_enabled": true,
                    "authorized_networks": [
                        "${google_compute_network.main.name}"
                    ]
                }
            },
            "tags": {
                "environment": "production"
            }
        }
    }
}
}

# STORAGE_BUCKET Resources

resource "storage_bucket" "resource" {
{
    "google_storage_bucket": {
        "main": {
            "name": "lang-ide-storage",
            "location": "US",
            "force_destroy": true,
            "uniform_bucket_level_access": true,
            "tags": {
                "environment": "production"
            }
        }
    }
}
}
