"""
DEPLOY/local/compose/local_dev_final.py
Local development environment with Docker Compose - Final corrected version
"""

from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass
from enum import Enum
import os
import json
import time
import subprocess
import yaml
from pathlib import Path
from datetime import datetime

class DevEnvironment(Enum):
    """Development environment types"""
    LOCAL = "local"
    DOCKER = "docker"
    MINIKUBE = "minikube"
    KIND = "kind"
    PODMAN = "podman"

class ServiceType(Enum):
    """Service types for local development"""
    WEB = "web"
    API = "api"
    DATABASE = "database"
    CACHE = "cache"
    QUEUE = "queue"
    SEARCH = "search"
    MONITORING = "monitoring"
    LOGGING = "logging"
    TESTING = "testing"

class VolumeType(Enum):
    """Volume types"""
    BIND_MOUNT = "bind"
    VOLUME = "volume"
    TMPFS = "tmpfs"
    NPIPE = "npipe"

@dataclass
class ComposeService:
    """Docker Compose service configuration"""
    name: str
    image: str
    build: Dict[str, Any]
    command: List[str]
    environment: Dict[str, str]
    volumes: List[str]
    ports: List[str]
    networks: List[str]
    depends_on: List[str]
    restart: str
    healthcheck: Dict[str, Any]
    labels: Dict[str, str]
    logging: Dict[str, Any]

@dataclass
class ComposeNetwork:
    """Docker Compose network configuration"""
    name: str
    driver: str
    driver_opts: Dict[str, str]
    labels: Dict[str, str]
    ipam: Dict[str, Any]

@dataclass
class ComposeVolume:
    """Docker Compose volume configuration"""
    name: str
    driver: str
    driver_opts: Dict[str, str]
    labels: Dict[str, str]
    external: bool

class LocalDev:
    """Local development environment with Docker Compose"""
    
    def __init__(self):
        self.services: Dict[str, ComposeService] = {}
        self.networks: Dict[str, ComposeNetwork] = {}
        self.volumes: Dict[str, ComposeVolume] = {}
        self.environments: Dict[str, Any] = {}
        self.compose_files: Dict[str, str] = {}
        self.dev_configs: Dict[str, Any] = {}
        self.hot_reload: Dict[str, bool] = {}
        self.debug_configs: Dict[str, Any] = {}
        
        # Initialize default configurations
        self._initialize_default_services()
        self._initialize_default_networks()
        self._initialize_default_volumes()
        self._initialize_default_environments()
    
    def create_compose_file(self, environment: str = "development", 
                          services: Optional[List[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Create Docker Compose file"""
        compose_config = {
            "version": "3.8",
            "services": {},
            "networks": {},
            "volumes": {}
        }
        
        if services:
            # Use provided services
            for service_config in services:
                service = self._create_service(service_config)
                compose_config["services"][service.name] = self._service_to_dict(service)
        else:
            # Use default services
            for service_name, service in self.services.items():
                compose_config["services"][service_name] = self._service_to_dict(service)
        
        # Add networks
        for network_name, network in self.networks.items():
            compose_config["networks"][network_name] = self._network_to_dict(network)
        
        # Add volumes
        for volume_name, volume in self.volumes.items():
            compose_config["volumes"][volume_name] = self._volume_to_dict(volume)
        
        # Save compose file
        filename = f"docker-compose.{environment}.yml"
        compose_config["services"] = self._process_environment_variables(compose_config["services"], environment)
        
        with open(filename, "w") as f:
            yaml.dump(compose_config, f, default_flow_style=False, indent=2)
        
        self.compose_files[environment] = filename
        
        return {
            "environment": environment,
            "filename": filename,
            "services_count": len(compose_config["services"]),
            "networks_count": len(compose_config["networks"]),
            "volumes_count": len(compose_config["volumes"]),
            "created_at": time.time()
        }
    
    def start_environment(self, environment: str = "development", 
                      detached: bool = True) -> Dict[str, Any]:
        """Start development environment"""
        try:
            compose_file = self.compose_files.get(environment, f"docker-compose.{environment}.yml")
            
            if not os.path.exists(compose_file):
                return {
                    "error": f"Compose file {compose_file} not found",
                    "environment": environment
                }
            
            # Build and start services
            cmd = ["docker-compose", "-f", compose_file]
            if detached:
                cmd.append("-d")
            cmd.append("up")
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300
            )
            
            return {
                "environment": environment,
                "compose_file": compose_file,
                "detached": detached,
                "success": result.returncode == 0,
                "output": result.stdout,
                "error": result.stderr,
                "started_at": time.time()
            }
        
        except Exception as e:
            return {
                "environment": environment,
                "error": str(e),
                "started_at": time.time()
            }
    
    def _create_service(self, service_config: Dict[str, Any]) -> ComposeService:
        """Create Docker Compose service"""
        return ComposeService(
            name=service_config["name"],
            image=service_config.get("image", ""),
            build=service_config.get("build", {}),
            command=service_config.get("command", []),
            environment=service_config.get("environment", {}),
            volumes=service_config.get("volumes", []),
            ports=service_config.get("ports", []),
            networks=service_config.get("networks", []),
            depends_on=service_config.get("depends_on", []),
            restart=service_config.get("restart", "unless-stopped"),
            healthcheck=service_config.get("healthcheck", {}),
            labels=service_config.get("labels", {}),
            logging=service_config.get("logging", {})
        )
    
    def _service_to_dict(self, service: ComposeService) -> Dict[str, Any]:
        """Convert service to dictionary"""
        service_dict = {
            "image": service.image,
            "restart": service.restart,
            "environment": service.environment,
            "volumes": service.volumes,
            "ports": service.ports,
            "networks": service.networks,
            "depends_on": service.depends_on,
            "labels": service.labels,
            "logging": service.logging
        }
        
        if service.build:
            service_dict["build"] = service.build
        
        if service.command:
            service_dict["command"] = service.command
        
        if service.healthcheck:
            service_dict["healthcheck"] = service.healthcheck
        
        return service_dict
    
    def _network_to_dict(self, network: ComposeNetwork) -> Dict[str, Any]:
        """Convert network to dictionary"""
        network_dict = {
            "driver": network.driver,
            "labels": network.labels
        }
        
        if network.driver_opts:
            network_dict["driver_opts"] = network.driver_opts
        
        if network.ipam:
            network_dict["ipam"] = network.ipam
        
        return network_dict
    
    def _volume_to_dict(self, volume: ComposeVolume) -> Dict[str, Any]:
        """Convert volume to dictionary"""
        volume_dict = {
            "external": volume.external
        }
        
        if volume.driver:
            volume_dict["driver"] = volume.driver
        
        if volume.driver_opts:
            volume_dict["driver_opts"] = volume.driver_opts
        
        if volume.labels:
            volume_dict["labels"] = volume.labels
        
        return volume_dict
    
    def _process_environment_variables(self, services: Dict[str, Any], 
                                   environment: str) -> Dict[str, Any]:
        """Process environment variables for specific environment"""
        env_config = self.environments.get(environment, {})
        
        for service_name, service in services.items():
            if env_config.get("variables"):
                service["environment"] = {
                    **service.get("environment", {}),
                    **env_config.get("variables", {})
                }
            
            if env_config.get("labels"):
                service["labels"] = {
                    **service.get("labels", {}),
                    **env_config.get("labels", {})
                }
        
        return services
    
    def _initialize_default_services(self):
        """Initialize default services"""
        # Web service
        self.services["web"] = ComposeService(
            name="web",
            image="lang-ide:latest",
            build={
                "context": ".",
                "dockerfile": "Dockerfile.dev"
            },
            command=["python", "app.py"],
            environment={
                "NODE_ENV": "development",
                "DEBUG": "true",
                "PORT": "8080",
                "DATABASE_URL": "postgresql://postgres:password@database:5432/lang_ide_dev",
                "REDIS_URL": "redis://cache:6379/0"
            },
            volumes=[
                ".:/app",
                "/app/node_modules"
            ],
            ports=[
                "8080:8080",
                "5678:5678"  # Debug port
            ],
            networks=["lang-ide-network"],
            depends_on=["database", "cache"],
            restart="unless-stopped",
            healthcheck={
                "test": ["CMD", "curl", "-f", "http://localhost:8080/health"],
                "interval": "30s",
                "timeout": "10s",
                "retries": 3
            },
            labels={
                "app": "lang-ide",
                "service": "web",
                "environment": "development"
            },
            logging={
                "driver": "json-file",
                "options": {
                    "max-size": "10m",
                    "max-file": "3"
                }
            }
        )
        
        # Database service
        self.services["database"] = ComposeService(
            name="database",
            image="postgres:15-alpine",
            build={},
            command=[],
            environment={
                "POSTGRES_DB": "lang_ide_dev",
                "POSTGRES_USER": "postgres",
                "POSTGRES_PASSWORD": "password",
                "PGDATA": "/var/lib/postgresql/data/pgdata"
            },
            volumes=[
                "postgres_data:/var/lib/postgresql/data"
            ],
            ports=[
                "5432:5432"
            ],
            networks=["lang-ide-network"],
            depends_on=[],
            restart="unless-stopped",
            healthcheck={
                "test": ["CMD-SHELL", "pg_isready -U postgres"],
                "interval": "10s",
                "timeout": "5s",
                "retries": 5
            },
            labels={
                "app": "lang-ide",
                "service": "database",
                "environment": "development"
            },
            logging={}
        )
        
        # Cache service
        self.services["cache"] = ComposeService(
            name="cache",
            image="redis:7-alpine",
            build={},
            command=[],
            environment={},
            volumes=[
                "redis_data:/data"
            ],
            ports=[
                "6379:6379"
            ],
            networks=["lang-ide-network"],
            depends_on=[],
            restart="unless-stopped",
            healthcheck={
                "test": ["CMD", "redis-cli", "ping"],
                "interval": "10s",
                "timeout": "3s",
                "retries": 3
            },
            labels={
                "app": "lang-ide",
                "service": "cache",
                "environment": "development"
            }
        )
        
        # Monitoring service
        self.services["monitoring"] = ComposeService(
            name="monitoring",
            image="grafana/grafana:latest",
            build={},
            command=[],
            environment={
                "GF_SECURITY_ADMIN_PASSWORD": "admin",
                "GF_USERS_ALLOW_SIGN_UP": "false"
            },
            volumes=[
                "grafana_data:/var/lib/grafana",
                "./monitoring/grafana/provisioning:/etc/grafana/provisioning"
            ],
            ports=[
                "3000:3000"
            ],
            networks=["lang-ide-network"],
            depends_on=[],
            restart="unless-stopped",
            healthcheck={
                "test": ["CMD-SHELL", "curl -f http://localhost:3000/api/health"],
                "interval": "30s",
                "timeout": "10s",
                "retries": 3
            },
            labels={
                "app": "lang-ide",
                "service": "monitoring",
                "environment": "development"
            },
            logging={}
        )
    
    def _initialize_default_networks(self):
        """Initialize default networks"""
        self.networks["lang-ide-network"] = ComposeNetwork(
            name="lang-ide-network",
            driver="bridge",
            driver_opts={},
            labels={
                "app": "lang-ide",
                "environment": "development"
            },
            ipam={
                "driver": "default",
                "config": [
                    {"subnet": "172.20.0.0/16"}
                ]
            }
        )
    
    def _initialize_default_volumes(self):
        """Initialize default volumes"""
        self.volumes["postgres_data"] = ComposeVolume(
            name="postgres_data",
            driver="local",
            driver_opts={},
            labels={
                "app": "lang-ide",
                "service": "database",
                "environment": "development"
            },
            external=False
        )
        
        self.volumes["redis_data"] = ComposeVolume(
            name="redis_data",
            driver="local",
            driver_opts={},
            labels={
                "app": "lang-ide",
                "service": "cache",
                "environment": "development"
            },
            external=False
        )
        
        self.volumes["grafana_data"] = ComposeVolume(
            name="grafana_data",
            driver="local",
            driver_opts={},
            labels={
                "app": "lang-ide",
                "service": "monitoring",
                "environment": "development"
            },
            external=False
        )
    
    def _initialize_default_environments(self):
        """Initialize default environments"""
        self.environments["development"] = {
            "name": "development",
            "variables": {
                "NODE_ENV": "development",
                "DEBUG": "true",
                "LOG_LEVEL": "debug"
            },
            "labels": {
                "environment": "development",
                "managed_by": "docker-compose"
            },
            "hot_reload": True,
            "debug_mode": True
        }
        
        self.environments["testing"] = {
            "name": "testing",
            "variables": {
                "NODE_ENV": "test",
                "DEBUG": "false",
                "LOG_LEVEL": "info"
            },
            "labels": {
                "environment": "testing",
                "managed_by": "docker-compose"
            },
            "hot_reload": False,
            "debug_mode": False
        }
        
        self.environments["staging"] = {
            "name": "staging",
            "variables": {
                "NODE_ENV": "staging",
                "DEBUG": "false",
                "LOG_LEVEL": "warn"
            },
            "labels": {
                "environment": "staging",
                "managed_by": "docker-compose"
            },
            "hot_reload": False,
            "debug_mode": False
        }

# Export main class
__all__ = ['LocalDev', 'ComposeService', 'ComposeNetwork', 'ComposeVolume', 'DevEnvironment', 'ServiceType', 'VolumeType']
