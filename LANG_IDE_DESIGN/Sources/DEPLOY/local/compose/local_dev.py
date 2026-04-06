"""
DEPLOY/local/compose/local_dev.py
Local development environment with Docker Compose
Primary source: COOKIE_DOG_Technical_Specifications.txt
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
                      services: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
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
        
        with open(filename, 'w') as f:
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
    
    def stop_environment(self, environment: str = "development", 
                     remove_volumes: bool = False) -> Dict[str, Any]:
        """Stop development environment"""
        try:
            compose_file = self.compose_files.get(environment, f"docker-compose.{environment}.yml")
            
            if not os.path.exists(compose_file):
                return {
                    "error": f"Compose file {compose_file} not found",
                    "environment": environment
                }
            
            # Stop services
            cmd = ["docker-compose", "-f", compose_file, "down"]
            if remove_volumes:
                cmd.append("-v")
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=120
            )
            
            return {
                "environment": environment,
                "compose_file": compose_file,
                "remove_volumes": remove_volumes,
                "success": result.returncode == 0,
                "output": result.stdout,
                "error": result.stderr,
                "stopped_at": time.time()
            }
        
        except Exception as e:
            return {
                "environment": environment,
                "error": str(e),
                "stopped_at": time.time()
            }
    
    def restart_service(self, service_name: str, environment: str = "development") -> Dict[str, Any]:
        """Restart specific service"""
        try:
            compose_file = self.compose_files.get(environment, f"docker-compose.{environment}.yml")
            
            if not os.path.exists(compose_file):
                return {
                    "error": f"Compose file {compose_file} not found",
                    "environment": environment,
                    "service_name": service_name
                }
            
            # Restart service
            result = subprocess.run(
                ["docker-compose", "-f", compose_file, "restart", service_name],
                capture_output=True,
                text=True,
                timeout=60
            )
            
            return {
                "environment": environment,
                "compose_file": compose_file,
                "service_name": service_name,
                "success": result.returncode == 0,
                "output": result.stdout,
                "error": result.stderr,
                "restarted_at": time.time()
            }
        
        except Exception as e:
            return {
                "environment": environment,
                "service_name": service_name,
                "error": str(e),
                "restarted_at": time.time()
            }
    
    def logs_service(self, service_name: str, environment: str = "development", 
                  follow: bool = False, tail: Optional[int] = None) -> Dict[str, Any]:
        """Get service logs"""
        try:
            compose_file = self.compose_files.get(environment, f"docker-compose.{environment}.yml")
            
            if not os.path.exists(compose_file):
                return {
                    "error": f"Compose file {compose_file} not found",
                    "environment": environment,
                    "service_name": service_name
                }
            
            # Get logs
            cmd = ["docker-compose", "-f", compose_file, "logs"]
            if follow:
                cmd.append("-f")
            if tail:
                cmd.extend(["--tail", str(tail)])
            cmd.append(service_name)
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            return {
                "environment": environment,
                "compose_file": compose_file,
                "service_name": service_name,
                "follow": follow,
                "tail": tail,
                "success": result.returncode == 0,
                "output": result.stdout,
                "error": result.stderr,
                "logs_at": time.time()
            }
        
        except Exception as e:
            return {
                "environment": environment,
                "service_name": service_name,
                "error": str(e),
                "logs_at": time.time()
            }
    
    def exec_service(self, service_name: str, command: List[str], 
                   environment: str = "development") -> Dict[str, Any]:
        """Execute command in service"""
        try:
            compose_file = self.compose_files.get(environment, f"docker-compose.{environment}.yml")
            
            if not os.path.exists(compose_file):
                return {
                    "error": f"Compose file {compose_file} not found",
                    "environment": environment,
                    "service_name": service_name
                }
            
            # Execute command
            cmd = ["docker-compose", "-f", compose_file, "exec", service_name] + command
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=60
            )
            
            return {
                "environment": environment,
                "compose_file": compose_file,
                "service_name": service_name,
                "command": command,
                "success": result.returncode == 0,
                "output": result.stdout,
                "error": result.stderr,
                "executed_at": time.time()
            }
        
        except Exception as e:
            return {
                "environment": environment,
                "service_name": service_name,
                "command": command,
                "error": str(e),
                "executed_at": time.time()
            }
    
    def setup_hot_reload(self, service_name: str, watch_paths: List[str], 
                        environment: str = "development") -> Dict[str, Any]:
        """Setup hot reload for development"""
        hot_reload_config = {
            "service_name": service_name,
            "watch_paths": watch_paths,
            "environment": environment,
            "enabled": True,
            "sync_strategy": "native",
            "debounce": 1000,  # milliseconds
            "polling": False,  # use native file system events
            "ignore_patterns": [
                "*.pyc",
                "*.pyo",
                "*.pyd",
                "__pycache__",
                ".git",
                ".svn",
                ".hg",
                ".DS_Store",
                "Thumbs.db"
            ]
        }
        
        self.hot_reload[f"{environment}_{service_name}"] = hot_reload_config
        
        return {
            "service_name": service_name,
            "environment": environment,
            "hot_reload_enabled": True,
            "watch_paths": watch_paths,
            "configured_at": time.time()
        }
    
    def setup_debug_mode(self, service_name: str, debug_config: Dict[str, Any],
                       environment: str = "development") -> Dict[str, Any]:
        """Setup debug mode for development"""
        debug_setup = {
            "service_name": service_name,
            "environment": environment,
            "enabled": debug_config.get("enabled", True),
            "port": debug_config.get("port", 5678),
            "host": debug_config.get("host", "0.0.0.0"),
            "wait_for_debugger": debug_config.get("wait_for_debugger", False),
            "pycharm_support": debug_config.get("pycharm_support", True),
            "vscode_support": debug_config.get("vscode_support", True),
            "remote_debugging": debug_config.get("remote_debugging", False)
        }
        
        self.debug_configs[f"{environment}_{service_name}"] = debug_setup
        
        return {
            "service_name": service_name,
            "environment": environment,
            "debug_enabled": debug_setup["enabled"],
            "debug_port": debug_setup["port"],
            "configured_at": time.time()
        }
    
    def get_environment_status(self, environment: str = "development") -> Dict[str, Any]:
        """Get environment status"""
        try:
            compose_file = self.compose_files.get(environment, f"docker-compose.{environment}.yml")
            
            if not os.path.exists(compose_file):
                return {
                    "environment": environment,
                    "error": f"Compose file {compose_file} not found"
                }
            
            # Get status
            result = subprocess.run(
                ["docker-compose", "-f", compose_file, "ps"],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            # Parse output
            services = []
            lines = result.stdout.split('\n')
            for line in lines[1:]:  # Skip header
                if line.strip():
                    parts = line.split()
                    if len(parts) >= 2:
                        services.append({
                            "name": parts[0],
                            "command": ' '.join(parts[1:]) if len(parts) > 1 else "",
                            "status": "running" if parts[0] and parts[0] != "" else "stopped"
                        })
            
            return {
                "environment": environment,
                "compose_file": compose_file,
                "services": services,
                "running_count": len([s for s in services if s["status"] == "running"]),
                "total_count": len(services),
                "status_at": time.time()
            }
        
        except Exception as e:
            return {
                "environment": environment,
                "error": str(e),
                "status_at": time.time()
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
            volumes=[
                "redis_data:/data"
            ],
            ports=[
                "6379:6379"
            ],
            networks=["lang-ide-network"],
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
            restart="unless-stopped",
            labels={
                "app": "lang-ide",
                "service": "monitoring",
                "environment": "development"
            }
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
    
    def save_configuration(self, filepath: str):
        """Save local development configuration"""
        config_data = {
            "services": {name: self._service_to_dict(service) for name, service in self.services.items()},
            "networks": {name: self._network_to_dict(network) for name, network in self.networks.items()},
            "volumes": {name: self._volume_to_dict(volume) for name, volume in self.volumes.items()},
            "environments": self.environments,
            "compose_files": self.compose_files,
            "dev_configs": self.dev_configs,
            "hot_reload": self.hot_reload,
            "debug_configs": self.debug_configs,
            "saved_at": time.time()
        }
        
        with open(filepath, 'w') as f:
            json.dump(config_data, f, indent=2, default=str)
    
    def load_configuration(self, filepath: str):
        """Load local development configuration"""
        try:
            with open(filepath, 'r') as f:
                config_data = json.load(f)
            
            # Restore configurations
            for name, service_data in config_data.get("services", {}).items():
                service = self._dict_to_service(service_data)
                self.services[name] = service
            
            for name, network_data in config_data.get("networks", {}).items():
                network = self._dict_to_network(network_data)
                self.networks[name] = network
            
            for name, volume_data in config_data.get("volumes", {}).items():
                volume = self._dict_to_volume(volume_data)
                self.volumes[name] = volume
            
            self.environments = config_data.get("environments", {})
            self.compose_files = config_data.get("compose_files", {})
            self.dev_configs = config_data.get("dev_configs", {})
            self.hot_reload = config_data.get("hot_reload", {})
            self.debug_configs = config_data.get("debug_configs", {})
            
            return True
        except Exception:
            return False
    
    def _dict_to_service(self, service_data: Dict[str, Any]) -> ComposeService:
        """Convert dictionary to service"""
        return ComposeService(
            name=service_data.get("name", ""),
            image=service_data.get("image", ""),
            build=service_data.get("build", {}),
            command=service_data.get("command", []),
            environment=service_data.get("environment", {}),
            volumes=service_data.get("volumes", []),
            ports=service_data.get("ports", []),
            networks=service_data.get("networks", []),
            depends_on=service_data.get("depends_on", []),
            restart=service_data.get("restart", "unless-stopped"),
            healthcheck=service_data.get("healthcheck", {}),
            labels=service_data.get("labels", {}),
            logging=service_data.get("logging", {})
        )
    
    def _dict_to_network(self, network_data: Dict[str, Any]) -> ComposeNetwork:
        """Convert dictionary to network"""
        return ComposeNetwork(
            name=network_data.get("name", ""),
            driver=network_data.get("driver", "bridge"),
            driver_opts=network_data.get("driver_opts", {}),
            labels=network_data.get("labels", {}),
            ipam=network_data.get("ipam", {})
        )
    
    def _dict_to_volume(self, volume_data: Dict[str, Any]) -> ComposeVolume:
        """Convert dictionary to volume"""
        return ComposeVolume(
            name=volume_data.get("name", ""),
            driver=volume_data.get("driver", "local"),
            driver_opts=volume_data.get("driver_opts", {}),
            labels=volume_data.get("labels", {}),
            external=volume_data.get("external", False)
        )

# Export main class
__all__ = ['LocalDev', 'ComposeService', 'ComposeNetwork', 'ComposeVolume', 'DevEnvironment', 'ServiceType', 'VolumeType']
