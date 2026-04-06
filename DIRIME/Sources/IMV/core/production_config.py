"""
Session 4 - Production Configuration
Configuración de producción para SUITE SOBERANA
"""

import os
import json
import logging
from typing import Dict, Any, Optional
from pathlib import Path
from dataclasses import dataclass, asdict


@dataclass
class ProductionConfig:
    """Configuración de producción para Session 4."""
    
    # Environment
    environment: str = "production"
    debug: bool = False
    
    # Server Settings
    host: str = "0.0.0.0"
    port: int = 8000
    workers: int = 4
    
    # Security
    secret_key: str = ""
    jwt_secret: str = ""
    allowed_hosts: list = None
    cors_origins: list = None
    
    # Database
    database_url: str = ""
    db_pool_size: int = 10
    db_max_overflow: int = 20
    
    # Monitoring
    monitoring_enabled: bool = True
    metrics_interval: int = 30
    health_check_interval: int = 60
    
    # Backup
    backup_enabled: bool = True
    backup_interval_hours: int = 24
    backup_retention_days: int = 30
    
    # Performance
    max_requests_per_second: int = 100
    cache_ttl_seconds: int = 300
    session_timeout_minutes: int = 30
    
    # Logging
    log_level: str = "INFO"
    log_format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    log_file: str = "logs/production.log"
    
    # Features
    social_components_enabled: bool = True
    crypto_seats_enabled: bool = True
    agent_loader_enabled: bool = True
    last_dinner_enabled: bool = True
    
    def __post_init__(self):
        if self.allowed_hosts is None:
            self.allowed_hosts = ["localhost", "127.0.0.1"]
        if self.cors_origins is None:
            self.cors_origins = ["http://localhost:3000"]


class ProductionEnvironment:
    """
    Gestor de entorno de producción para Session 4.
    Maneja configuración, logging y optimizaciones de producción.
    """
    
    def __init__(self, config_path: Optional[Path] = None):
        self.config_path = config_path or Path("config/production.json")
        self.config = ProductionConfig()
        self.logger = None
        self._initialized = False
    
    def initialize(self) -> bool:
        """Inicializar entorno de producción."""
        if self._initialized:
            return True
        
        try:
            # Cargar configuración desde archivo o variables de entorno
            self._load_configuration()
            
            # Configurar logging
            self._setup_logging()
            
            # Crear directorios necesarios
            self._create_directories()
            
            # Validar configuración
            if not self._validate_configuration():
                return False
            
            self._initialized = True
            self._log_info("Production environment initialized successfully")
            return True
            
        except Exception as e:
            print(f"❌ Failed to initialize production environment: {e}")
            return False
    
    def _load_configuration(self):
        """Cargar configuración desde archivo o variables de entorno."""
        # Intentar cargar desde archivo
        if self.config_path.exists():
            with open(self.config_path) as f:
                file_config = json.load(f)
                for key, value in file_config.items():
                    if hasattr(self.config, key):
                        setattr(self.config, key, value)
        
        # Override con variables de entorno
        env_mappings = {
            'SUITE_HOST': 'host',
            'SUITE_PORT': 'port',
            'SUITE_SECRET_KEY': 'secret_key',
            'SUITE_DATABASE_URL': 'database_url',
            'SUITE_LOG_LEVEL': 'log_level',
            'SUITE_WORKERS': 'workers',
        }
        
        for env_var, config_attr in env_mappings.items():
            value = os.getenv(env_var)
            if value:
                # Convertir tipos si es necesario
                if config_attr == 'port' or config_attr == 'workers':
                    value = int(value)
                elif config_attr == 'debug':
                    value = value.lower() == 'true'
                
                setattr(self.config, config_attr, value)
    
    def _setup_logging(self):
        """Configurar sistema de logging."""
        log_dir = Path(self.config.log_file).parent
        log_dir.mkdir(parents=True, exist_ok=True)
        
        logging.basicConfig(
            level=getattr(logging, self.config.log_level.upper()),
            format=self.config.log_format,
            handlers=[
                logging.FileHandler(self.config.log_file),
                logging.StreamHandler()
            ]
        )
        
        self.logger = logging.getLogger("suite_production")
    
    def _create_directories(self):
        """Crear directorios necesarios para producción."""
        dirs = [
            "logs",
            "backups",
            "data/production",
            "runtime/production",
        ]
        
        for dir_path in dirs:
            Path(dir_path).mkdir(parents=True, exist_ok=True)
    
    def _validate_configuration(self) -> bool:
        """Validar configuración de producción."""
        required_fields = ['secret_key', 'database_url']
        
        for field in required_fields:
            value = getattr(self.config, field, None)
            if not value:
                print(f"❌ Missing required configuration: {field}")
                return False
        
        return True
    
    def _log_info(self, message: str):
        """Log mensaje informativo."""
        if self.logger:
            self.logger.info(message)
        else:
            print(f"[INFO] {message}")
    
    def _log_error(self, message: str):
        """Log mensaje de error."""
        if self.logger:
            self.logger.error(message)
        else:
            print(f"[ERROR] {message}")
    
    def get_config(self) -> ProductionConfig:
        """Obtener configuración actual."""
        return self.config
    
    def save_configuration(self, output_path: Optional[Path] = None):
        """Guardar configuración actual en archivo."""
        output_path = output_path or self.config_path
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        config_dict = asdict(self.config)
        
        # No guardar secretos en texto plano
        secrets = ['secret_key', 'jwt_secret']
        for secret in secrets:
            if config_dict.get(secret):
                config_dict[secret] = "***REDACTED***"
        
        with open(output_path, 'w') as f:
            json.dump(config_dict, f, indent=2)
        
        return output_path
    
    def get_environment_info(self) -> Dict[str, Any]:
        """Obtener información del entorno."""
        import sys
        import platform
        
        return {
            'environment': self.config.environment,
            'python_version': sys.version,
            'platform': platform.platform(),
            'debug_mode': self.config.debug,
            'monitoring_enabled': self.config.monitoring_enabled,
            'features': {
                'social_components': self.config.social_components_enabled,
                'crypto_seats': self.config.crypto_seats_enabled,
                'agent_loader': self.config.agent_loader_enabled,
                'last_dinner': self.config.last_dinner_enabled,
            }
        }
    
    def is_production_ready(self) -> bool:
        """Verificar si el sistema está listo para producción."""
        checks = {
            'initialized': self._initialized,
            'config_valid': self._validate_configuration(),
            'logging_setup': self.logger is not None,
            'monitoring_enabled': self.config.monitoring_enabled,
            'backup_enabled': self.config.backup_enabled,
        }
        
        all_passed = all(checks.values())
        
        if not all_passed:
            failed = [k for k, v in checks.items() if not v]
            self._log_error(f"Production checks failed: {failed}")
        
        return all_passed
    
    def generate_env_template(self) -> str:
        """Generar template de variables de entorno."""
        template = """# SUITE SOBERANA - Production Environment Variables
# Session 4 - Production Configuration

# Server Configuration
SUITE_HOST=0.0.0.0
SUITE_PORT=8000
SUITE_WORKERS=4

# Security (REQUIRED - Change these!)
SUITE_SECRET_KEY=your-secret-key-here
SUITE_JWT_SECRET=your-jwt-secret-here

# Database
SUITE_DATABASE_URL=sqlite:///data/production/suite.db

# Logging
SUITE_LOG_LEVEL=INFO

# Feature Flags
SUITE_SOCIAL_COMPONENTS_ENABLED=true
SUITE_CRYPTO_SEATS_ENABLED=true
SUITE_AGENT_LOADER_ENABLED=true
SUITE_LAST_DINNER_ENABLED=true

# Monitoring
SUITE_MONITORING_ENABLED=true
SUITE_METRICS_INTERVAL=30

# Backup
SUITE_BACKUP_ENABLED=true
SUITE_BACKUP_INTERVAL_HOURS=24
"""
        return template


# Singleton
_env_instance = None

def get_production_env() -> ProductionEnvironment:
    """Obtener instancia singleton del entorno de producción."""
    global _env_instance
    if _env_instance is None:
        _env_instance = ProductionEnvironment()
    return _env_instance


def initialize_production() -> bool:
    """Inicializar sistema en modo producción."""
    env = get_production_env()
    return env.initialize()


if __name__ == "__main__":
    print("=== Session 4 - Production Configuration Demo ===\n")
    
    # Crear entorno de producción
    env = get_production_env()
    
    # Configurar valores de demo
    env.config.secret_key = "demo-secret-key"
    env.config.database_url = "sqlite:///demo.db"
    
    # Inicializar
    if env.initialize():
        print("✅ Production environment initialized")
        
        # Mostrar información
        info = env.get_environment_info()
        print(f"\nEnvironment: {info['environment']}")
        print(f"Features enabled:")
        for feature, enabled in info['features'].items():
            status = "✅" if enabled else "❌"
            print(f"  {status} {feature}")
        
        # Verificar readiness
        if env.is_production_ready():
            print("\n✅ System is PRODUCTION READY")
        else:
            print("\n⚠️ System needs configuration before production")
        
        # Generar template
        print("\n=== Environment Template ===")
        print(env.generate_env_template())
    else:
        print("❌ Failed to initialize production environment")
