
# Terraform configuration for LANG_DESIGN_IDE
# Generated at: 2026-03-24T22:27:24.636376

terraform {
  required_version = ">= 1.0"
  required_providers {
    {
      "aws": {
            "region": "us-west-2",
            "profile": "default",
            "version": "~> 4.0"
      }
}
  }
}


# VPC Resources

resource "vpc" "resource" {
{
    "aws_vpc": {
        "main": {
            "cidr_block": "10.0.0.0/16",
            "enable_dns_hostnames": true,
            "enable_dns_support": true,
            "tags": {
                "Name": "lang-ide-vpc",
                "Environment": "production"
            }
        }
    }
}
}

# SUBNETS Resources

resource "subnets" "resource" {
{
    "aws_subnet": {
        "public": {
            "vpc_id": "${aws_vpc.main.id}",
            "cidr_block": "10.0.1.0/24",
            "availability_zone": "us-west-2a",
            "map_public_ip_on_launch": true,
            "tags": {
                "Name": "lang-ide-public"
            }
        },
        "private": {
            "vpc_id": "${aws_vpc.main.id}",
            "cidr_block": "10.0.2.0/24",
            "availability_zone": "us-west-2b",
            "map_public_ip_on_launch": false,
            "tags": {
                "Name": "lang-ide-private"
            }
        }
    }
}
}

# SECURITY_GROUPS Resources

resource "security_groups" "resource" {
{
    "aws_security_group": {
        "web": {
            "name": "lang-ide-web-sg",
            "description": "Security group for web servers",
            "vpc_id": "${aws_vpc.main.id}",
            "ingress": [
                {
                    "from_port": 80,
                    "to_port": 80,
                    "protocol": "tcp",
                    "cidr_blocks": [
                        "0.0.0.0/0"
                    ]
                },
                {
                    "from_port": 443,
                    "to_port": 443,
                    "protocol": "tcp",
                    "cidr_blocks": [
                        "0.0.0.0/0"
                    ]
                }
            ],
            "egress": [
                {
                    "from_port": 0,
                    "to_port": 0,
                    "protocol": "-1",
                    "cidr_blocks": [
                        "0.0.0.0/0"
                    ]
                }
            ],
            "tags": {
                "Name": "lang-ide-web-sg"
            }
        }
    }
}
}

# INSTANCES Resources

resource "instances" "resource" {
{
    "aws_instance": {
        "web": {
            "ami": "ami-0c55b159cbfafe1f0",
            "instance_type": "t3.micro",
            "subnet_id": "${aws_subnet.public.id}",
            "vpc_security_group_ids": [
                "${aws_security_group.web.id}"
            ],
            "associate_public_ip_address": true,
            "user_data": "#!/bin/bash\necho 'Hello from Terraform' > /var/www/html/index.html\n",
            "tags": {
                "Name": "lang-ide-web"
            }
        }
    }
}
}

# LOAD_BALANCER Resources

resource "load_balancer" "resource" {
{
    "aws_lb": {
        "main": {
            "name": "lang-ide-lb",
            "internal": false,
            "load_balancer_type": "application",
            "subnets": [
                "${aws_subnet.public.id}"
            ],
            "security_groups": [
                "${aws_security_group.web.id}"
            ],
            "tags": {
                "Name": "lang-ide-lb"
            }
        }
    }
}
}

# RDS Resources

resource "rds" "resource" {
{
    "aws_db_instance": {
        "main": {
            "identifier": "lang-ide-db",
            "engine": "postgres",
            "engine_version": "13.7",
            "instance_class": "db.t3.micro",
            "allocated_storage": 20,
            "storage_type": "gp2",
            "db_name": "lang_ide",
            "username": "postgres",
            "password": "changeme123!",
            "vpc_security_group_ids": [
                "${aws_security_group.web.id}"
            ],
            "db_subnet_group_name": "${aws_subnet.private.id}",
            "skip_final_snapshot": false,
            "tags": {
                "Name": "lang-ide-rds"
            }
        }
    }
}
}

# S3 Resources

resource "s3" "resource" {
{
    "aws_s3_bucket": {
        "main": {
            "bucket": "lang-ide-storage",
            "acl": "private",
            "force_destroy": true,
            "tags": {
                "Name": "lang-ide-s3"
            }
        }
    }
}
}
