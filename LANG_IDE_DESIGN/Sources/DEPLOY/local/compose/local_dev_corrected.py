
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum
import os
import json
import time
import subprocess
import yaml
from datetime import datetime

class DevEnvironment(Enum):
    LOCAL = "local"
    DOCKER = "docker"
    MINIKUBE = "minikube"
    KIND = "kind"
    PODMAN = "podman"

@dataclass
class ComposeService:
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

class LocalDev:
    def __init__(self):
        self.services = {}
        self.networks = {}
        self.volumes = {}
        self.environments = {}
        self.compose_files = {}
        self._initialize_defaults()
    
    def _initialize_defaults(self):
        # Web service
        self.services["web"] = ComposeService(
            name="web",
            image="lang-ide:latest",
            build={"context": ".", "dockerfile": "Dockerfile.dev"},
            command=["python", "app.py"],
            environment={"NODE_ENV": "development", "DEBUG": "true"},
            volumes=[".:/app"],
            ports=["8080:8080"],
            networks=["lang-ide-network"],
            depends_on=["database"],
            restart="unless-stopped",
            healthcheck={"test": ["CMD", "curl", "-f", "http://localhost:8080/health"]},
            labels={"app": "lang-ide"},
            logging={}
        )
        
        # Database service
        self.services["database"] = ComposeService(
            name="database",
            image="postgres:15-alpine",
            build={},
            command=[],
            environment={"POSTGRES_DB": "lang_ide_dev"},
            volumes=["postgres_data:/var/lib/postgresql/data"],
            ports=["5432:5432"],
            networks=["lang-ide-network"],
            depends_on=[],
            restart="unless-stopped",
            healthcheck={"test": ["CMD-SHELL", "pg_isready -U postgres"]},
            labels={"app": "lang-ide"},
            logging={}
        )
        
        # Network
        self.networks["lang-ide-network"] = {
            "driver": "bridge",
            "labels": {"app": "lang-ide"}
        }
        
        # Volume
        self.volumes["postgres_data"] = {
            "driver": "local",
            "external": False
        }
        
        # Environment
        self.environments["development"] = {
            "variables": {"NODE_ENV": "development"},
            "labels": {"environment": "development"}
        }
