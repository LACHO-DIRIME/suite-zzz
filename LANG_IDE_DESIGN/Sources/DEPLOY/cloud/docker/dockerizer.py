"""
DEPLOY/cloud/docker/dockerizer.py
Docker containerization for LANG_DESIGN_IDE
Primary source: COOKIE_DOG_Evolution_Roadmap.txt (Year 3-4 cloud goals)
"""

from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass
from enum import Enum
import os
import json
import time
import subprocess
from pathlib import Path
from datetime import datetime

class DockerImageType(Enum):
    """Docker image types"""
    BASE = "base"
    APPLICATION = "application"
    DEVELOPMENT = "development"
    PRODUCTION = "production"
    TESTING = "testing"
    SECURITY = "security"

class BuildStrategy(Enum):
    """Docker build strategies"""
    MULTI_STAGE = "multi_stage"
    SINGLE_STAGE = "single_stage"
    LAYERED = "layered"
    OPTIMIZED = "optimized"

class ContainerRuntime(Enum):
    """Container runtime options"""
    DOCKER = "docker"
    PODMAN = "podman"
    CONTAINERD = "containerd"

@dataclass
class DockerImage:
    """Docker image configuration"""
    name: str
    tag: str
    image_type: DockerImageType
    base_image: str
    build_args: Dict[str, str]
    labels: Dict[str, str]
    environment: Dict[str, str]
    volumes: List[str]
    ports: List[str]
    health_check: Dict[str, Any]
    security: Dict[str, Any]

@dataclass
class DockerContainer:
    """Docker container configuration"""
    name: str
    image: str
    command: List[str]
    args: List[str]
    environment: Dict[str, str]
    volumes: Dict[str, Any]
    ports: Dict[str, Any]
    networks: List[str]
    restart_policy: str
    resource_limits: Dict[str, Any]
    health_check: Dict[str, Any]
    depends_on: List[str]
    security: Dict[str, Any]

@dataclass
class DockerComposeService:
    """Docker Compose service configuration"""
    name: str
    build: Dict[str, Any]
    image: str
    command: List[str]
    environment: Dict[str, str]
    volumes: List[str]
    ports: List[str]
    networks: List[str]
    depends_on: List[str]
    restart: str
    health_check: Dict[str, Any]
    deploy: Dict[str, Any]

class Dockerizer:
    """Docker containerization for LANG_DESIGN_IDE"""
    
    def __init__(self):
        self.images: Dict[str, DockerImage] = {}
        self.containers: Dict[str, DockerContainer] = {}
        self.compose_services: Dict[str, DockerComposeService] = {}
        self.dockerfiles: Dict[str, str] = {}
        self.build_configs: Dict[str, Any] = {}
        self.registry_configs: Dict[str, Any] = {}
        self.security_scans: Dict[str, Any] = {}
        
        # Initialize default configurations
        self._initialize_default_images()
        self._initialize_default_containers()
        self._initialize_default_compose()
    
    def create_dockerfile(self, service_name: str, config: Dict[str, Any]) -> str:
        """Create Dockerfile for service"""
        dockerfile_content = self._generate_dockerfile_content(service_name, config)
        
        dockerfile_path = f"Dockerfile.{service_name}"
        self.dockerfiles[service_name] = dockerfile_content
        
        return dockerfile_path
    
    def build_image(self, image_name: str, dockerfile_path: str, 
                   build_args: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
        """Build Docker image"""
        try:
            # Prepare build command
            build_cmd = ["docker", "build"]
            
            if build_args:
                for key, value in build_args.items():
                    build_cmd.extend(["--build-arg", f"{key}={value}"])
            
            build_cmd.extend(["-t", image_name, "-f", dockerfile_path, "."])
            
            # Execute build
            result = subprocess.run(
                build_cmd,
                capture_output=True,
                text=True,
                timeout=1800  # 30 minutes
            )
            
            build_result = {
                "image_name": image_name,
                "dockerfile_path": dockerfile_path,
                "success": result.returncode == 0,
                "output": result.stdout,
                "error": result.stderr,
                "build_time": time.time(),
                "image_id": self._extract_image_id(result.stdout) if result.returncode == 0 else None
            }
            
            return build_result
        
        except subprocess.TimeoutExpired:
            return {
                "image_name": image_name,
                "dockerfile_path": dockerfile_path,
                "success": False,
                "error": "Build timeout (30 minutes)",
                "build_time": time.time()
            }
        except Exception as e:
            return {
                "image_name": image_name,
                "dockerfile_path": dockerfile_path,
                "success": False,
                "error": str(e),
                "build_time": time.time()
            }
    
    def create_compose_file(self, services: List[Dict[str, Any]], 
                         compose_version: str = "3.8") -> str:
        """Create Docker Compose file"""
        compose_content = {
            "version": compose_version,
            "services": {}
        }
        
        for service_config in services:
            service_name = service_config["name"]
            compose_service = self._create_compose_service(service_config)
            compose_content["services"][service_name] = self._compose_service_to_dict(compose_service)
        
        # Add networks and volumes if needed
        compose_content["networks"] = {
            "ide_network": {
                "driver": "bridge"
            }
        }
        
        compose_content["volumes"] = {
            "ide_data": {
                "driver": "local"
            },
            "ide_logs": {
                "driver": "local"
            }
        }
        
        return json.dumps(compose_content, indent=2)
    
    def push_to_registry(self, image_name: str, registry_url: str, 
                       credentials: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
        """Push image to registry"""
        try:
            # Tag image for registry
            tagged_image = f"{registry_url}/{image_name}"
            
            # Prepare push command
            if credentials:
                # Login to registry
                login_cmd = [
                    "docker", "login",
                    "-u", credentials["username"],
                    "-p", credentials["password"],
                    registry_url
                ]
                
                login_result = subprocess.run(
                    login_cmd,
                    capture_output=True,
                    text=True,
                    timeout=60
                )
                
                if login_result.returncode != 0:
                    return {
                        "image_name": image_name,
                        "registry_url": registry_url,
                        "success": False,
                        "error": f"Registry login failed: {login_result.stderr}"
                    }
            
            # Push image
            push_cmd = ["docker", "push", tagged_image]
            
            result = subprocess.run(
                push_cmd,
                capture_output=True,
                text=True,
                timeout=1800  # 30 minutes
            )
            
            push_result = {
                "image_name": image_name,
                "registry_url": registry_url,
                "tagged_image": tagged_image,
                "success": result.returncode == 0,
                "output": result.stdout,
                "error": result.stderr,
                "push_time": time.time()
            }
            
            return push_result
        
        except Exception as e:
            return {
                "image_name": image_name,
                "registry_url": registry_url,
                "success": False,
                "error": str(e),
                "push_time": time.time()
            }
    
    def scan_image_security(self, image_name: str) -> Dict[str, Any]:
        """Scan Docker image for security vulnerabilities"""
        try:
            # Use Docker Scout or Trivy for security scanning
            scan_cmd = ["docker", "scout", "cves", image_name]
            
            result = subprocess.run(
                scan_cmd,
                capture_output=True,
                text=True,
                timeout=300  # 5 minutes
            )
            
            # Parse scan results
            vulnerabilities = self._parse_security_scan_results(result.stdout)
            
            scan_result = {
                "image_name": image_name,
                "scan_time": time.time(),
                "vulnerabilities": vulnerabilities,
                "critical_count": len([v for v in vulnerabilities if v["severity"] == "critical"]),
                "high_count": len([v for v in vulnerabilities if v["severity"] == "high"]),
                "medium_count": len([v for v in vulnerabilities if v["severity"] == "medium"]),
                "low_count": len([v for v in vulnerabilities if v["severity"] == "low"]),
                "scan_success": result.returncode == 0,
                "scan_output": result.stdout,
                "scan_error": result.stderr
            }
            
            self.security_scans[image_name] = scan_result
            
            return scan_result
        
        except Exception as e:
            return {
                "image_name": image_name,
                "scan_time": time.time(),
                "vulnerabilities": [],
                "scan_success": False,
                "scan_error": str(e)
            }
    
    def optimize_dockerfile(self, dockerfile_path: str, strategy: BuildStrategy = BuildStrategy.MULTI_STAGE) -> str:
        """Optimize Dockerfile using specified strategy"""
        try:
            with open(dockerfile_path, 'r') as f:
                dockerfile_content = f.read()
            
            if strategy == BuildStrategy.MULTI_STAGE:
                return self._optimize_multi_stage(dockerfile_content)
            elif strategy == BuildStrategy.OPTIMIZED:
                return self._optimize_size(dockerfile_content)
            elif strategy == BuildStrategy.LAYERED:
                return self._optimize_layers(dockerfile_content)
            else:
                return dockerfile_content
        
        except Exception as e:
            return f"# Error optimizing Dockerfile: {str(e)}"
    
    def create_development_environment(self, project_root: str) -> Dict[str, Any]:
        """Create development Docker environment"""
        dev_config = {
            "project_root": project_root,
            "docker_compose": {
                "version": "3.8",
                "services": {
                    "ide": {
                        "build": {
                            "context": ".",
                            "dockerfile": "Dockerfile.dev"
                        },
                        "ports": ["8080:8080"],
                        "volumes": [
                            ".:/app",
                            "/var/run/docker.sock:/var/run/docker.sock"
                        ],
                        "environment": {
                            "NODE_ENV": "development",
                            "DEBUG": "true"
                        },
                        "command": ["npm", "run", "dev"],
                        "restart": "unless-stopped"
                    },
                    "database": {
                        "image": "postgres:15",
                        "environment": {
                            "POSTGRES_DB": "lang_ide_dev",
                            "POSTGRES_USER": "dev_user",
                            "POSTGRES_PASSWORD": "dev_password"
                        },
                        "volumes": ["postgres_data:/var/lib/postgresql/data"],
                        "ports": ["5432:5432"]
                    },
                    "redis": {
                        "image": "redis:7-alpine",
                        "ports": ["6379:6379"],
                        "volumes": ["redis_data:/data"]
                    }
                },
                "volumes": {
                    "postgres_data": {},
                    "redis_data": {}
                }
            }
        }
        
        # Create development Dockerfile
        dev_dockerfile = self._create_development_dockerfile()
        
        # Create development compose file
        dev_compose_path = os.path.join(project_root, "docker-compose.dev.yml")
        with open(dev_compose_path, 'w') as f:
            f.write(json.dumps(dev_config["docker_compose"], indent=2))
        
        with open(os.path.join(project_root, "Dockerfile.dev"), 'w') as f:
            f.write(dev_dockerfile)
        
        return {
            "environment_type": "development",
            "docker_compose_path": dev_compose_path,
            "dockerfile_path": os.path.join(project_root, "Dockerfile.dev"),
            "services": list(dev_config["docker_compose"]["services"].keys()),
            "created_at": time.time()
        }
    
    def create_production_environment(self, project_root: str) -> Dict[str, Any]:
        """Create production Docker environment"""
        prod_config = {
            "project_root": project_root,
            "docker_compose": {
                "version": "3.8",
                "services": {
                    "ide": {
                        "image": "lang-ide:latest",
                        "ports": ["80:8080"],
                        "environment": {
                            "NODE_ENV": "production",
                            "PORT": "8080"
                        },
                        "restart": "unless-stopped",
                        "healthcheck": {
                            "test": ["CMD", "curl", "-f", "http://localhost:8080/health"],
                            "interval": "30s",
                            "timeout": "10s",
                            "retries": 3
                        },
                        "deploy": {
                            "replicas": 3,
                            "resources": {
                                "limits": {
                                    "cpus": "1.0",
                                    "memory": "1G"
                                },
                                "reservations": {
                                    "cpus": "0.5",
                                    "memory": "512M"
                                }
                            }
                        }
                    },
                    "nginx": {
                        "image": "nginx:alpine",
                        "ports": ["443:443", "80:80"],
                        "volumes": [
                            "./nginx.conf:/etc/nginx/nginx.conf",
                            "ssl_certs:/etc/nginx/ssl"
                        ],
                        "depends_on": ["ide"],
                        "restart": "unless-stopped"
                    }
                },
                "volumes": {
                    "ssl_certs": {
                        "driver": "local"
                    }
                }
            }
        }
        
        # Create production Dockerfile
        prod_dockerfile = self._create_production_dockerfile()
        
        # Create production compose file
        prod_compose_path = os.path.join(project_root, "docker-compose.prod.yml")
        with open(prod_compose_path, 'w') as f:
            f.write(json.dumps(prod_config["docker_compose"], indent=2))
        
        with open(os.path.join(project_root, "Dockerfile.prod"), 'w') as f:
            f.write(prod_dockerfile)
        
        return {
            "environment_type": "production",
            "docker_compose_path": prod_compose_path,
            "dockerfile_path": os.path.join(project_root, "Dockerfile.prod"),
            "services": list(prod_config["docker_compose"]["services"].keys()),
            "created_at": time.time()
        }
    
    def _generate_dockerfile_content(self, service_name: str, config: Dict[str, Any]) -> str:
        """Generate Dockerfile content"""
        base_image = config.get("base_image", "python:3.11-slim")
        app_type = config.get("app_type", "python")
        
        dockerfile_lines = [
            f"FROM {base_image} as builder",
            "",
            "# Set working directory",
            "WORKDIR /app",
            "",
            "# Copy requirements and install dependencies",
            "COPY requirements.txt .",
            "RUN pip install --no-cache-dir -r requirements.txt",
            "",
            "# Copy application code",
            "COPY . .",
            "",
            "# Create non-root user",
            "RUN groupadd -r appuser && useradd -r -g appuser appuser",
            "USER appuser",
            "",
            "# Expose port",
            "EXPOSE 8080",
            "",
            "# Health check",
            "HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \\",
            "  CMD curl -f http://localhost:8080/health || exit 1",
            "",
            "# Start command",
            'CMD ["python", "app.py"]'
        ]
        
        return "\n".join(dockerfile_lines)
    
    def _create_compose_service(self, service_config: Dict[str, Any]) -> DockerComposeService:
        """Create Docker Compose service"""
        return DockerComposeService(
            name=service_config["name"],
            build=service_config.get("build", {}),
            image=service_config.get("image", ""),
            command=service_config.get("command", []),
            environment=service_config.get("environment", {}),
            volumes=service_config.get("volumes", []),
            ports=service_config.get("ports", []),
            networks=service_config.get("networks", ["ide_network"]),
            depends_on=service_config.get("depends_on", []),
            restart=service_config.get("restart", "unless-stopped"),
            health_check=service_config.get("health_check", {}),
            deploy=service_config.get("deploy", {})
        )
    
    def _compose_service_to_dict(self, service: DockerComposeService) -> Dict[str, Any]:
        """Convert Docker Compose service to dictionary"""
        service_dict = {
            "build": service.build,
            "image": service.image,
            "command": service.command,
            "environment": service.environment,
            "volumes": service.volumes,
            "ports": service.ports,
            "networks": service.networks,
            "depends_on": service.depends_on,
            "restart": service.restart,
            "healthcheck": service.health_check
        }
        
        if service.deploy:
            service_dict["deploy"] = service.deploy
        
        return service_dict
    
    def _extract_image_id(self, build_output: str) -> Optional[str]:
        """Extract image ID from build output"""
        for line in build_output.split('\n'):
            if line.startswith("Successfully built "):
                return line.split()[-1]
        return None
    
    def _parse_security_scan_results(self, scan_output: str) -> List[Dict[str, Any]]:
        """Parse security scan results"""
        vulnerabilities = []
        
        # Simplified parsing of Docker Scout output
        for line in scan_output.split('\n'):
            if "CVE-" in line:
                parts = line.split()
                if len(parts) >= 3:
                    vulnerabilities.append({
                        "cve": parts[0],
                        "severity": parts[1].lower(),
                        "package": parts[2] if len(parts) > 2 else "unknown",
                        "description": line
                    })
        
        return vulnerabilities
    
    def _optimize_multi_stage(self, dockerfile_content: str) -> str:
        """Optimize Dockerfile with multi-stage build"""
        # Add multi-stage optimization
        optimized = dockerfile_content
        
        # Add build stage optimization comments
        if "FROM " in dockerfile_content and " as builder" not in dockerfile_content:
            optimized = dockerfile_content.replace(
                "FROM python:3.11-slim",
                "FROM python:3.11-slim as builder",
                1
            )
        
        # Add final stage
        if "FROM python:3.11-slim" not in dockerfile_content:
            optimized += "\n\nFROM python:3.11-slim as runtime\nCOPY --from=builder /app /app\nUSER appuser"
        
        return optimized
    
    def _optimize_size(self, dockerfile_content: str) -> str:
        """Optimize Dockerfile for smaller image size"""
        optimizations = [
            "# Use .dockerignore to exclude unnecessary files",
            "# Combine RUN commands to reduce layers",
            "# Remove package manager cache",
            "# Use alpine images when possible",
            "# Remove development dependencies"
        ]
        
        return f"# Size Optimizations\n" + "\n".join(optimizations) + "\n\n" + dockerfile_content
    
    def _optimize_layers(self, dockerfile_content: str) -> str:
        """Optimize Dockerfile layering"""
        layer_optimizations = [
            "# Order commands from least to most frequently changing",
            "# Combine related commands",
            "# Use .dockerignore effectively",
            "# Minimize number of RUN commands"
        ]
        
        return f"# Layer Optimizations\n" + "\n".join(layer_optimizations) + "\n\n" + dockerfile_content
    
    def _create_development_dockerfile(self) -> str:
        """Create development Dockerfile"""
        return """FROM python:3.11-slim

WORKDIR /app

# Install development dependencies
RUN pip install --no-cache-dir pytest pytest-cov black flake8

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create non-root user
RUN groupadd -r appuser && useradd -r -g appuser appuser
USER appuser

# Expose port
EXPOSE 8080

# Start command
CMD ["python", "app.py"]
"""
    
    def _create_production_dockerfile(self) -> str:
        """Create production Dockerfile"""
        return """FROM python:3.11-slim as builder

WORKDIR /app

# Install build dependencies
RUN pip install --no-cache-dir --user poetry

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

# Production stage
FROM python:3.11-slim

WORKDIR /app

# Copy application from builder
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /app /app

# Create non-root user
RUN groupadd -r appuser && useradd -r -g appuser appuser
USER appuser

# Expose port
EXPOSE 8080

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \\
  CMD curl -f http://localhost:8080/health || exit 1

# Start command
CMD ["python", "app.py"]
"""
    
    def _initialize_default_images(self):
        """Initialize default Docker images"""
        self.images = {
            "lang-ide-base": DockerImage(
                name="lang-ide-base",
                tag="latest",
                image_type=DockerImageType.BASE,
                base_image="python:3.11-slim",
                build_args={},
                labels={
                    "maintainer": "LANG_DESIGN_IDE Team",
                    "version": "1.0.0",
                    "description": "Base image for LANG_DESIGN_IDE"
                },
                environment={"PYTHONUNBUFFERED": "1"},
                volumes=[],
                ports=["8080"],
                health_check={
                    "test": ["CMD", "curl", "-f", "http://localhost:8080/health"],
                    "interval": "30s",
                    "timeout": "10s",
                    "retries": 3
                },
                security={
                    "user": "appuser",
                    "no_root": True
                }
            ),
            "lang-ide-app": DockerImage(
                name="lang-ide-app",
                tag="latest",
                image_type=DockerImageType.APPLICATION,
                base_image="lang-ide-base:latest",
                build_args={"NODE_ENV": "production"},
                labels={
                    "maintainer": "LANG_DESIGN_IDE Team",
                    "version": "1.0.0",
                    "description": "Application image for LANG_DESIGN_IDE"
                },
                environment={"NODE_ENV": "production", "PORT": "8080"},
                volumes=["/app/data"],
                ports=["8080"],
                health_check={
                    "test": ["CMD", "curl", "-f", "http://localhost:8080/health"],
                    "interval": "30s",
                    "timeout": "10s",
                    "retries": 3
                },
                security={
                    "user": "appuser",
                    "no_root": True,
                    "read_only": True
                }
            )
        }
    
    def _initialize_default_containers(self):
        """Initialize default Docker containers"""
        self.containers = {
            "lang-ide-web": DockerContainer(
                name="lang-ide-web",
                image="lang-ide-app:latest",
                command=["python", "app.py"],
                args=[],
                environment={"NODE_ENV": "production", "PORT": "8080"},
                volumes={"/app/data": "/data"},
                ports={"8080/tcp": 8080},
                networks=["ide_network"],
                restart_policy="unless-stopped",
                resource_limits={
                    "memory": "1G",
                    "cpus": "1.0"
                },
                health_check={
                    "test": ["CMD", "curl", "-f", "http://localhost:8080/health"],
                    "interval": "30s",
                    "timeout": "10s",
                    "retries": 3
                },
                depends_on=[],
                security={
                    "user": "appuser",
                    "no_root": True,
                    "read_only": True
                }
            )
        }
    
    def _initialize_default_compose(self):
        """Initialize default Docker Compose configuration"""
        self.compose_services = {
            "ide": DockerComposeService(
                name="ide",
                build={"context": ".", "dockerfile": "Dockerfile"},
                image="",
                command=["python", "app.py"],
                environment={"NODE_ENV": "development", "PORT": "8080"},
                volumes=[".:/app"],
                ports=["8080:8080"],
                networks=["ide_network"],
                depends_on=[],
                restart="unless-stopped",
                health_check={
                    "test": ["CMD", "curl", "-f", "http://localhost:8080/health"],
                    "interval": "30s",
                    "timeout": "10s",
                    "retries": 3
                },
                deploy={
                    "resources": {
                        "limits": {
                            "memory": "512M",
                            "cpus": "0.5"
                        }
                    }
                }
            )
        }
    
    def save_configuration(self, filepath: str):
        """Save Docker configuration"""
        config_data = {
            "images": {name: self._image_to_dict(image) for name, image in self.images.items()},
            "containers": {name: self._container_to_dict(container) for name, container in self.containers.items()},
            "compose_services": {name: self._compose_service_to_dict(service) for name, service in self.compose_services.items()},
            "dockerfiles": self.dockerfiles,
            "build_configs": self.build_configs,
            "registry_configs": self.registry_configs,
            "security_scans": self.security_scans,
            "saved_at": time.time()
        }
        
        with open(filepath, 'w') as f:
            json.dump(config_data, f, indent=2, default=str)
    
    def load_configuration(self, filepath: str):
        """Load Docker configuration"""
        try:
            with open(filepath, 'r') as f:
                config_data = json.load(f)
            
            # Restore configurations
            for name, image_data in config_data.get("images", {}).items():
                image = self._dict_to_image(image_data)
                self.images[name] = image
            
            for name, container_data in config_data.get("containers", {}).items():
                container = self._dict_to_container(container_data)
                self.containers[name] = container
            
            for name, service_data in config_data.get("compose_services", {}).items():
                service = self._dict_to_compose_service(service_data)
                self.compose_services[name] = service
            
            self.dockerfiles = config_data.get("dockerfiles", {})
            self.build_configs = config_data.get("build_configs", {})
            self.registry_configs = config_data.get("registry_configs", {})
            self.security_scans = config_data.get("security_scans", {})
            
            return True
        except Exception:
            return False
    
    def _image_to_dict(self, image: DockerImage) -> Dict[str, Any]:
        """Convert Docker image to dictionary"""
        return {
            "name": image.name,
            "tag": image.tag,
            "image_type": image.image_type.value,
            "base_image": image.base_image,
            "build_args": image.build_args,
            "labels": image.labels,
            "environment": image.environment,
            "volumes": image.volumes,
            "ports": image.ports,
            "health_check": image.health_check,
            "security": image.security
        }
    
    def _dict_to_image(self, image_data: Dict[str, Any]) -> DockerImage:
        """Convert dictionary to Docker image"""
        return DockerImage(
            name=image_data["name"],
            tag=image_data["tag"],
            image_type=DockerImageType(image_data["image_type"]),
            base_image=image_data["base_image"],
            build_args=image_data.get("build_args", {}),
            labels=image_data.get("labels", {}),
            environment=image_data.get("environment", {}),
            volumes=image_data.get("volumes", []),
            ports=image_data.get("ports", []),
            health_check=image_data.get("health_check", {}),
            security=image_data.get("security", {})
        )
    
    def _container_to_dict(self, container: DockerContainer) -> Dict[str, Any]:
        """Convert Docker container to dictionary"""
        return {
            "name": container.name,
            "image": container.image,
            "command": container.command,
            "args": container.args,
            "environment": container.environment,
            "volumes": container.volumes,
            "ports": container.ports,
            "networks": container.networks,
            "restart_policy": container.restart_policy,
            "resource_limits": container.resource_limits,
            "health_check": container.health_check,
            "depends_on": container.depends_on,
            "security": container.security
        }
    
    def _dict_to_container(self, container_data: Dict[str, Any]) -> DockerContainer:
        """Convert dictionary to Docker container"""
        return DockerContainer(
            name=container_data["name"],
            image=container_data["image"],
            command=container_data.get("command", []),
            args=container_data.get("args", []),
            environment=container_data.get("environment", {}),
            volumes=container_data.get("volumes", {}),
            ports=container_data.get("ports", {}),
            networks=container_data.get("networks", []),
            restart_policy=container_data.get("restart_policy", "unless-stopped"),
            resource_limits=container_data.get("resource_limits", {}),
            health_check=container_data.get("health_check", {}),
            depends_on=container_data.get("depends_on", []),
            security=container_data.get("security", {})
        )
    
    def _compose_service_to_dict(self, service: DockerComposeService) -> Dict[str, Any]:
        """Convert Docker Compose service to dictionary"""
        service_dict = {
            "build": service.build,
            "image": service.image,
            "command": service.command,
            "environment": service.environment,
            "volumes": service.volumes,
            "ports": service.ports,
            "networks": service.networks,
            "depends_on": service.depends_on,
            "restart": service.restart,
            "healthcheck": service.health_check
        }
        
        if service.deploy:
            service_dict["deploy"] = service.deploy
        
        return service_dict
    
    def _dict_to_compose_service(self, service_data: Dict[str, Any]) -> DockerComposeService:
        """Convert dictionary to Docker Compose service"""
        return DockerComposeService(
            name=service_data.get("name", ""),
            build=service_data.get("build", {}),
            image=service_data.get("image", ""),
            command=service_data.get("command", []),
            environment=service_data.get("environment", {}),
            volumes=service_data.get("volumes", []),
            ports=service_data.get("ports", []),
            networks=service_data.get("networks", []),
            depends_on=service_data.get("depends_on", []),
            restart=service_data.get("restart", "unless-stopped"),
            health_check=service_data.get("healthcheck", {}),
            deploy=service_data.get("deploy", {})
        )

# Export main class
__all__ = ['Dockerizer', 'DockerImage', 'DockerContainer', 'DockerComposeService', 'DockerImageType', 'BuildStrategy', 'ContainerRuntime']
