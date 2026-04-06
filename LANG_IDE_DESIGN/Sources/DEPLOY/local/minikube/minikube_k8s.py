"""
DEPLOY/local/minikube/minikube_k8s.py
Minikube local Kubernetes cluster management
Primary source: COOKIE_DOG_Technical_Specifications.txt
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

class MinikubeDriver(Enum):
    """Minikube driver types"""
    VIRTUALBOX = "virtualbox"
    VMWARE = "vmware"
    HYPER_V = "hyperv"
    DOCKER = "docker"
    PODMAN = "podman"
    QEMU2 = "qemu2"
    NONE = "none"

class MinikubeStatus(Enum):
    """Minikube cluster status"""
    RUNNING = "Running"
    STOPPED = "Stopped"
    STARTING = "Starting"
    STOPPING = "Stopping"
    ERROR = "Error"
    UNKNOWN = "Unknown"

class AddonType(Enum):
    """Minikube addon types"""
    INGRESS = "ingress"
    METRICS_SERVER = "metrics-server"
    DASHBOARD = "dashboard"
    DEFAULT = "default"
    CNI = "cni"
    STORAGE_PROVISIONER = "storage-provisioner"

class NodeSize(Enum):
    """Minikube node sizes"""
    MINIKUBE = "minikube"
    SMALL = "small"
    MEDIUM = "medium"
    LARGE = "large"
    XSMALL = "xsmall"
    XLARGE = "xlarge"
    CUSTOM = "custom"

@dataclass
class MinikubeCluster:
    """Minikube cluster configuration"""
    name: str
    driver: MinikubeDriver
    kubernetes_version: str
    node_size: NodeSize
    cpus: int
    memory: int
    disk_size: str
    addons: List[str]
    extra_config: Dict[str, Any]
    host_path: str
    kubeconfig_path: str
    status: MinikubeStatus
    created_at: datetime
    metadata: Dict[str, Any]

@dataclass
class MinikubeAddons:
    """Minikube addons configuration"""
    enabled: List[str]
    disabled: List[str]
    configs: Dict[str, Any]
    versions: Dict[str, str]

@dataclass
class MinikubeProfile:
    """Minikube profile configuration"""
    name: str
    driver: MinikubeDriver
    kubernetes_version: str
    addons: MinikubeAddons
    config: Dict[str, Any]
    created_at: datetime

class MinikubeManager:
    """Minikube local Kubernetes cluster management"""
    
    def __init__(self):
        self.clusters: Dict[str, MinikubeCluster] = {}
        self.profiles: Dict[str, MinikubeProfile] = {}
        self.addons: Dict[str, MinikubeAddons] = {}
        self.configs: Dict[str, Any] = {}
        self.status_cache: Dict[str, Dict[str, Any]] = {}
        
        # Initialize default configurations
        self._initialize_default_clusters()
        self._initialize_default_profiles()
        self._initialize_default_addons()
    
    def create_cluster(self, cluster_config: Dict[str, Any]) -> MinikubeCluster:
        """Create Minikube cluster"""
        cluster = MinikubeCluster(
            name=cluster_config.get("name", "minikube"),
            driver=MinikubeDriver(cluster_config.get("driver", "docker")),
            kubernetes_version=cluster_config.get("kubernetes_version", "v1.21.0"),
            node_size=NodeSize(cluster_config.get("node_size", "medium")),
            cpus=cluster_config.get("cpus", 2),
            memory=cluster_config.get("memory", 4096),
            disk_size=cluster_config.get("disk_size", "20g"),
            addons=cluster_config.get("addons", []),
            extra_config=cluster_config.get("extra_config", {}),
            host_path=cluster_config.get("host_path", f"{cluster_config.get('name', 'minikube')}-host"),
            kubeconfig_path=cluster_config.get("kubeconfig_path", "~/.kube/config-minikube"),
            status=MinikubeStatus.UNKNOWN,
            created_at=datetime.now(),
            metadata=cluster_config.get("metadata", {})
        )
        
        self.clusters[cluster.name] = cluster
        return cluster
    
    def start_cluster(self, cluster_name: str, 
                   wait_for_ready: bool = True) -> Dict[str, Any]:
        """Start Minikube cluster"""
        try:
            if cluster_name not in self.clusters:
                return {
                    "error": f"Cluster {cluster_name} not found",
                    "cluster_name": cluster_name
                }
            
            cluster = self.clusters[cluster_name]
            
            # Build minikube start command
            cmd = ["minikube", "start", "--driver", cluster.driver.value]
            
            # Add configuration options
            if cluster.cpus:
                cmd.extend(["--cpus", str(cluster.cpus)])
            
            if cluster.memory:
                cmd.extend(["--memory", f"{cluster.memory}"])
            
            if cluster.disk_size:
                cmd.extend(["--disk-size", cluster.disk_size])
            
            if cluster.kubernetes_version:
                cmd.extend(["--kubernetes-version", cluster.kubernetes_version])
            
            if cluster.extra_config:
                for key, value in cluster.extra_config.items():
                    cmd.extend([f"--{key}", str(value)])
            
            cmd.append(cluster_name)
            
            # Execute command
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300
            )
            
            # Update cluster status
            cluster.status = MinikubeStatus.STARTING
            
            if wait_for_ready:
                # Wait for cluster to be ready
                ready_result = self._wait_for_cluster_ready(cluster_name)
                if ready_result["ready"]:
                    cluster.status = MinikubeStatus.RUNNING
                else:
                    cluster.status = MinikubeStatus.ERROR
            else:
                cluster.status = MinikubeStatus.RUNNING
            
            return {
                "cluster_name": cluster_name,
                "driver": cluster.driver.value,
                "success": result.returncode == 0,
                "output": result.stdout,
                "error": result.stderr,
                "started_at": time.time(),
                "status": cluster.status.value
            }
        
        except Exception as e:
            if cluster_name in self.clusters:
                self.clusters[cluster_name].status = MinikubeStatus.ERROR
            
            return {
                "cluster_name": cluster_name,
                "error": str(e),
                "started_at": time.time()
            }
    
    def stop_cluster(self, cluster_name: str, 
                  delete: bool = False) -> Dict[str, Any]:
        """Stop Minikube cluster"""
        try:
            if cluster_name not in self.clusters:
                return {
                    "error": f"Cluster {cluster_name} not found",
                    "cluster_name": cluster_name
                }
            
            cluster = self.clusters[cluster_name]
            
            # Build minikube stop/delete command
            cmd = ["minikube", "delete" if delete else "stop", cluster_name]
            
            # Execute command
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=180
            )
            
            # Update cluster status
            cluster.status = MinikubeStatus.STOPPED if not delete else MinikubeStatus.UNKNOWN
            
            return {
                "cluster_name": cluster_name,
                "deleted": delete,
                "success": result.returncode == 0,
                "output": result.stdout,
                "error": result.stderr,
                "stopped_at": time.time(),
                "status": cluster.status.value
            }
        
        except Exception as e:
            if cluster_name in self.clusters:
                self.clusters[cluster_name].status = MinikubeStatus.ERROR
            
            return {
                "cluster_name": cluster_name,
                "error": str(e),
                "stopped_at": time.time()
            }
    
    def get_cluster_status(self, cluster_name: str) -> Dict[str, Any]:
        """Get Minikube cluster status"""
        try:
            # Execute minikube status command
            result = subprocess.run(
                ["minikube", "status", cluster_name, "--format", "json"],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode == 0:
                status_data = json.loads(result.stdout)
                
                # Update cluster status
                if cluster_name in self.clusters:
                    cluster = self.clusters[cluster_name]
                    cluster.status = MinikubeStatus(status_data.get("status", "Unknown"))
                
                return {
                    "cluster_name": cluster_name,
                    "status": status_data.get("status"),
                    "driver": status_data.get("driver"),
                    "kubernetes_version": status_data.get("kubernetes_version"),
                    "node": status_data.get("node"),
                    "endpoints": status_data.get("endpoints"),
                    "host": status_data.get("host"),
                    "kubeconfig": status_data.get("kubeconfig"),
                    "minikube_status": status_data.get("minikube_status"),
                    "status_at": time.time()
                }
            else:
                return {
                    "cluster_name": cluster_name,
                    "error": "Cluster not found in configuration",
                    "status_at": time.time()
                }
        
        except Exception as e:
            return {
                "cluster_name": cluster_name,
                "error": str(e),
                "status_at": time.time()
            }
    
    def enable_addon(self, cluster_name: str, addon: str, 
                   config: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Enable Minikube addon"""
        try:
            if cluster_name not in self.clusters:
                return {
                    "error": f"Cluster {cluster_name} not found",
                    "cluster_name": cluster_name
                }
            
            # Build minikube addons enable command
            cmd = ["minikube", "addons", "enable", addon, cluster_name]
            
            if config:
                for key, value in config.items():
                    cmd.extend([f"--{key}", str(value)])
            
            # Execute command
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=120
            )
            
            # Update addons configuration
            if cluster_name in self.clusters:
                cluster = self.clusters[cluster_name]
                if addon not in cluster.addons:
                    cluster.addons.append(addon)
            
            return {
                "cluster_name": cluster_name,
                "addon": addon,
                "config": config,
                "success": result.returncode == 0,
                "output": result.stdout,
                "error": result.stderr,
                "enabled_at": time.time()
            }
        
        except Exception as e:
            return {
                "cluster_name": cluster_name,
                "addon": addon,
                "error": str(e),
                "enabled_at": time.time()
            }
    
    def disable_addon(self, cluster_name: str, addon: str) -> Dict[str, Any]:
        """Disable Minikube addon"""
        try:
            if cluster_name not in self.clusters:
                return {
                    "error": f"Cluster {cluster_name} not found",
                    "cluster_name": cluster_name
                }
            
            # Build minikube addons disable command
            cmd = ["minikube", "addons", "disable", addon, cluster_name]
            
            # Execute command
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=120
            )
            
            # Update addons configuration
            if cluster_name in self.clusters:
                cluster = self.clusters[cluster_name]
                if addon in cluster.addons:
                    cluster.addons.remove(addon)
            
            return {
                "cluster_name": cluster_name,
                "addon": addon,
                "success": result.returncode == 0,
                "output": result.stdout,
                "error": result.stderr,
                "disabled_at": time.time()
            }
        
        except Exception as e:
            return {
                "cluster_name": cluster_name,
                "addon": addon,
                "error": str(e),
                "disabled_at": time.time()
            }
    
    def get_addons_status(self, cluster_name: str) -> Dict[str, Any]:
        """Get Minikube addons status"""
        try:
            # Execute minikube addons list command
            result = subprocess.run(
                ["minikube", "addons", "list", cluster_name, "--format", "json"],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode == 0:
                addons_data = json.loads(result.stdout)
                
                return {
                    "cluster_name": cluster_name,
                    "addons": addons_data.get("addons", {}),
                    "status_at": time.time()
                }
            else:
                return {
                    "cluster_name": cluster_name,
                    "error": "Failed to get addons status",
                    "status_at": time.time()
                }
        
        except Exception as e:
            return {
                "cluster_name": cluster_name,
                "error": str(e),
                "status_at": time.time()
            }
    
    def get_cluster_info(self, cluster_name: str) -> Dict[str, Any]:
        """Get detailed cluster information"""
        try:
            # Execute minikube info command
            result = subprocess.run(
                ["minikube", "info", cluster_name, "--format", "json"],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode == 0:
                info_data = json.loads(result.stdout)
                
                return {
                    "cluster_name": cluster_name,
                    "info": info_data,
                    "status_at": time.time()
                }
            else:
                return {
                    "cluster_name": cluster_name,
                    "error": "Failed to get cluster info",
                    "status_at": time.time()
                }
        
        except Exception as e:
            return {
                "cluster_name": cluster_name,
                "error": str(e),
                "status_at": time.time()
            }
    
    def create_profile(self, profile_config: Dict[str, Any]) -> MinikubeProfile:
        """Create Minikube profile"""
        profile = MinikubeProfile(
            name=profile_config.get("name", "default"),
            driver=MinikubeDriver(profile_config.get("driver", "docker")),
            kubernetes_version=profile_config.get("kubernetes_version", "v1.21.0"),
            addons=MinikubeAddons(
                enabled=profile_config.get("addons", {}).get("enabled", []),
                disabled=profile_config.get("addons", {}).get("disabled", []),
                configs=profile_config.get("addons", {}).get("configs", {}),
                versions=profile_config.get("addons", {}).get("versions", {})
            ),
            config=profile_config.get("config", {}),
            created_at=datetime.now()
        )
        
        self.profiles[profile.name] = profile
        return profile
    
    def use_profile(self, profile_name: str) -> Dict[str, Any]:
        """Use Minikube profile"""
        try:
            # Execute minikube profile set command
            result = subprocess.run(
                ["minikube", "profile", "set", profile_name],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            return {
                "profile_name": profile_name,
                "success": result.returncode == 0,
                "output": result.stdout,
                "error": result.stderr,
                "set_at": time.time()
            }
        
        except Exception as e:
            return {
                "profile_name": profile_name,
                "error": str(e),
                "set_at": time.time()
            }
    
    def get_profile_list(self) -> Dict[str, Any]:
        """Get Minikube profile list"""
        try:
            # Execute minikube profile list command
            result = subprocess.run(
                ["minikube", "profile", "list", "--format", "json"],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode == 0:
                profiles_data = json.loads(result.stdout)
                
                return {
                    "profiles": profiles_data.get("profiles", []),
                    "current": profiles_data.get("current"),
                    "status_at": time.time()
                }
            else:
                return {
                    "error": "Failed to get profile list",
                    "status_at": time.time()
                }
        
        except Exception as e:
            return {
                "error": str(e),
                "status_at": time.time()
            }
    
    def _wait_for_cluster_ready(self, cluster_name: str, timeout: int = 300) -> Dict[str, Any]:
        """Wait for cluster to be ready"""
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            try:
                # Check cluster status
                status_result = self.get_cluster_status(cluster_name)
                
                if status_result.get("status") == "Running":
                    return {
                        "ready": True,
                        "status": status_result.get("status"),
                        "wait_time": time.time() - start_time
                    }
                
                time.sleep(5)
            
            except Exception:
                time.sleep(5)
                continue
        
        return {
            "ready": False,
            "status": "Timeout",
            "wait_time": timeout
        }
    
    def _initialize_default_clusters(self):
        """Initialize default clusters"""
        # Development cluster
        self.clusters["dev"] = MinikubeCluster(
            name="dev",
            driver=MinikubeDriver.DOCKER,
            kubernetes_version="v1.21.0",
            node_size=NodeSize.MEDIUM,
            cpus=2,
            memory=4096,
            disk_size="20g",
            addons=["ingress", "metrics-server", "dashboard"],
            extra_config={
                "kubernetes-version": "v1.21.0",
                "docker-opt": "default-ulimits=*",
                "container-runtime": "containerd"
            },
            host_path="/tmp/minikube-dev-host",
            kubeconfig_path="~/.kube/config-minikube-dev",
            status=MinikubeStatus.UNKNOWN,
            created_at=datetime.now(),
            metadata={
                "environment": "development",
                "purpose": "Local development",
                "project": "lang-ide"
            }
        )
        
        # Testing cluster
        self.clusters["test"] = MinikubeCluster(
            name="test",
            driver=MinikubeDriver.DOCKER,
            kubernetes_version="v1.20.0",
            node_size=NodeSize.SMALL,
            cpus=1,
            memory=2048,
            disk_size="10g",
            addons=["ingress", "metrics-server"],
            extra_config={
                "kubernetes-version": "v1.20.0",
                "docker-opt": "default-ulimits=*"
            },
            host_path="/tmp/minikube-test-host",
            kubeconfig_path="~/.kube/config-minikube-test",
            status=MinikubeStatus.UNKNOWN,
            created_at=datetime.now(),
            metadata={
                "environment": "testing",
                "purpose": "Integration testing",
                "project": "lang-ide"
            }
        )
    
    def _initialize_default_profiles(self):
        """Initialize default profiles"""
        # Development profile
        self.profiles["dev"] = MinikubeProfile(
            name="dev",
            driver=MinikubeDriver.DOCKER,
            kubernetes_version="v1.21.0",
            addons=MinikubeAddons(
                enabled=["ingress", "metrics-server", "dashboard"],
                disabled=[],
                configs={
                    "ingress": {"domains": "dev.local"},
                    "metrics-server": {"metrics-server-secure": "false"},
                    "dashboard": {"dashboard-url": "http://127.0.0.1:30000"}
                },
                versions={}
            ),
            config={
                "memory": "4096",
                "cpus": "2",
                "disk-size": "20g"
            },
            created_at=datetime.now()
        )
        
        # Testing profile
        self.profiles["test"] = MinikubeProfile(
            name="test",
            driver=MinikubeDriver.DOCKER,
            kubernetes_version="v1.20.0",
            addons=MinikubeAddons(
                enabled=["ingress", "metrics-server"],
                disabled=["dashboard"],
                configs={
                    "ingress": {"domains": "test.local"},
                    "metrics-server": {"metrics-server-secure": "true"}
                },
                versions={}
            ),
            config={
                "memory": "2048",
                "cpus": "1",
                "disk-size": "10g"
            },
            created_at=datetime.now()
        )
    
    def _initialize_default_addons(self):
        """Initialize default addon configurations"""
        self.addons["default"] = MinikubeAddons(
            enabled=["ingress", "metrics-server", "dashboard"],
            disabled=[],
            configs={
                "ingress": {
                    "domains": "minikube.local",
                    "namespace": "default"
                },
                "metrics-server": {
                    "metrics-server-secure": "false",
                    "metrics-server-port": "8443"
                },
                "dashboard": {
                    "dashboard-url": "http://127.0.0.1:30000",
                    "dashboard-namespace": "kube-system"
                }
            },
            versions={
                "ingress": "v1.20.0",
                "metrics-server": "v0.5.2",
                "dashboard": "v2.7.0"
            }
        )
        
        self.addons["production"] = MinikubeAddons(
            enabled=["ingress", "metrics-server"],
            disabled=["dashboard"],
            configs={
                "ingress": {
                    "domains": "prod.local",
                    "namespace": "production"
                },
                "metrics-server": {
                    "metrics-server-secure": "true",
                    "metrics-server-port": "8443"
                }
            },
            versions={
                "ingress": "v1.20.0",
                "metrics-server": "v0.5.2"
            }
        )
    
    def save_configuration(self, filepath: str):
        """Save Minikube configuration"""
        config_data = {
            "clusters": {name: self._cluster_to_dict(cluster) for name, cluster in self.clusters.items()},
            "profiles": {name: self._profile_to_dict(profile) for name, profile in self.profiles.items()},
            "addons": {name: self._addons_to_dict(addons) for name, addons in self.addons.items()},
            "configs": self.configs,
            "status_cache": self.status_cache,
            "saved_at": time.time()
        }
        
        with open(filepath, 'w') as f:
            json.dump(config_data, f, indent=2, default=str)
    
    def load_configuration(self, filepath: str):
        """Load Minikube configuration"""
        try:
            with open(filepath, 'r') as f:
                config_data = json.load(f)
            
            # Restore configurations
            for name, cluster_data in config_data.get("clusters", {}).items():
                cluster = self._dict_to_cluster(cluster_data)
                self.clusters[name] = cluster
            
            for name, profile_data in config_data.get("profiles", {}).items():
                profile = self._dict_to_profile(profile_data)
                self.profiles[name] = profile
            
            for name, addons_data in config_data.get("addons", {}).items():
                addons = self._dict_to_addons(addons_data)
                self.addons[name] = addons
            
            self.configs = config_data.get("configs", {})
            self.status_cache = config_data.get("status_cache", {})
            
            return True
        except Exception:
            return False
    
    def _cluster_to_dict(self, cluster: MinikubeCluster) -> Dict[str, Any]:
        """Convert cluster to dictionary"""
        return {
            "name": cluster.name,
            "driver": cluster.driver.value,
            "kubernetes_version": cluster.kubernetes_version,
            "node_size": cluster.node_size.value,
            "cpus": cluster.cpus,
            "memory": cluster.memory,
            "disk_size": cluster.disk_size,
            "addons": cluster.addons,
            "extra_config": cluster.extra_config,
            "host_path": cluster.host_path,
            "kubeconfig_path": cluster.kubeconfig_path,
            "status": cluster.status.value,
            "created_at": cluster.created_at.isoformat(),
            "metadata": cluster.metadata
        }
    
    def _dict_to_cluster(self, cluster_data: Dict[str, Any]) -> MinikubeCluster:
        """Convert dictionary to cluster"""
        return MinikubeCluster(
            name=cluster_data["name"],
            driver=MinikubeDriver(cluster_data["driver"]),
            kubernetes_version=cluster_data.get("kubernetes_version", "v1.21.0"),
            node_size=NodeSize(cluster_data.get("node_size", "medium")),
            cpus=cluster_data.get("cpus", 2),
            memory=cluster_data.get("memory", 4096),
            disk_size=cluster_data.get("disk_size", "20g"),
            addons=cluster_data.get("addons", []),
            extra_config=cluster_data.get("extra_config", {}),
            host_path=cluster_data.get("host_path", ""),
            kubeconfig_path=cluster_data.get("kubeconfig_path", "~/.kube/config-minikube"),
            status=MinikubeStatus(cluster_data.get("status", "unknown")),
            created_at=datetime.fromisoformat(cluster_data.get("created_at", datetime.now().isoformat())),
            metadata=cluster_data.get("metadata", {})
        )
    
    def _profile_to_dict(self, profile: MinikubeProfile) -> Dict[str, Any]:
        """Convert profile to dictionary"""
        return {
            "name": profile.name,
            "driver": profile.driver.value,
            "kubernetes_version": profile.kubernetes_version,
            "addons": {
                "enabled": profile.addons.enabled,
                "disabled": profile.addons.disabled,
                "configs": profile.addons.configs,
                "versions": profile.addons.versions
            },
            "config": profile.config,
            "created_at": profile.created_at.isoformat()
        }
    
    def _dict_to_profile(self, profile_data: Dict[str, Any]) -> MinikubeProfile:
        """Convert dictionary to profile"""
        return MinikubeProfile(
            name=profile_data["name"],
            driver=MinikubeDriver(profile_data["driver"]),
            kubernetes_version=profile_data.get("kubernetes_version", "v1.21.0"),
            addons=MinikubeAddons(
                enabled=profile_data.get("addons", {}).get("enabled", []),
                disabled=profile_data.get("addons", {}).get("disabled", []),
                configs=profile_data.get("addons", {}).get("configs", {}),
                versions=profile_data.get("addons", {}).get("versions", {})
            ),
            config=profile_data.get("config", {}),
            created_at=datetime.fromisoformat(profile_data.get("created_at", datetime.now().isoformat()))
        )
    
    def _addons_to_dict(self, addons: MinikubeAddons) -> Dict[str, Any]:
        """Convert addons to dictionary"""
        return {
            "enabled": addons.enabled,
            "disabled": addons.disabled,
            "configs": addons.configs,
            "versions": addons.versions
        }
    
    def _dict_to_addons(self, addons_data: Dict[str, Any]) -> MinikubeAddons:
        """Convert dictionary to addons"""
        return MinikubeAddons(
            enabled=addons_data.get("enabled", []),
            disabled=addons_data.get("disabled", []),
            configs=addons_data.get("configs", {}),
            versions=addons_data.get("versions", {})
        )

# Export main class
__all__ = ['MinikubeManager', 'MinikubeCluster', 'MinikubeProfile', 'MinikubeAddons', 'MinikubeDriver', 'MinikubeStatus', 'AddonType', 'NodeSize']
