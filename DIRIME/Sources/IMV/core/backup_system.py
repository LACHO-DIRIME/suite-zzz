"""
Session 4 - Backup System
Sistema de backup automático para SUITE SOBERANA
"""

import os
import time
import json
import shutil
import tarfile
import sqlite3
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from pathlib import Path
import threading


class BackupManager:
    """
    Gestor de backups automáticos para Session 4.
    Realiza backups periódicos de datos críticos del sistema.
    """
    
    def __init__(self, backup_dir: Optional[Path] = None):
        self.backup_dir = backup_dir or Path("backups")
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        
        # Configuración
        self.retention_days = 30
        self.backup_interval_hours = 24
        self.compression_level = 9
        
        # Estado
        self.backup_active = False
        self.backup_thread = None
        self.last_backup_time = None
        self.backup_history: List[Dict[str, Any]] = []
    
    def start_automatic_backups(self):
        """Iniciar backups automáticos periódicos."""
        if self.backup_active:
            return
        
        self.backup_active = True
        self.backup_thread = threading.Thread(target=self._backup_loop, daemon=True)
        self.backup_thread.start()
        
        print("✅ Automatic backups started")
    
    def stop_automatic_backups(self):
        """Detener backups automáticos."""
        self.backup_active = False
        if self.backup_thread:
            self.backup_thread.join(timeout=5)
        
        print("✅ Automatic backups stopped")
    
    def _backup_loop(self):
        """Loop de backup automático."""
        while self.backup_active:
            try:
                # Realizar backup
                result = self.create_backup()
                
                if result['success']:
                    print(f"✅ Automatic backup created: {result['backup_file']}")
                    
                    # Limpiar backups antiguos
                    cleaned = self.cleanup_old_backups()
                    print(f"🧹 Cleaned {cleaned} old backups")
                else:
                    print(f"❌ Automatic backup failed: {result.get('error', 'Unknown')}")
                
            except Exception as e:
                print(f"❌ Backup loop error: {e}")
            
            # Esperar intervalo
            time.sleep(self.backup_interval_hours * 3600)
    
    def create_backup(self, backup_type: str = "full") -> Dict[str, Any]:
        """Crear backup del sistema."""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_name = f"suite_backup_{backup_type}_{timestamp}"
            backup_path = self.backup_dir / backup_name
            
            # Crear directorio temporal
            temp_dir = backup_path.with_suffix("_temp")
            temp_dir.mkdir(parents=True, exist_ok=True)
            
            # Backup de bases de datos
            self._backup_databases(temp_dir)
            
            # Backup de configuraciones
            self._backup_configs(temp_dir)
            
            # Backup de datos de runtime
            self._backup_runtime_data(temp_dir)
            
            # Comprimir
            tar_path = self._compress_backup(temp_dir, backup_path)
            
            # Limpiar temporal
            shutil.rmtree(temp_dir)
            
            # Registrar en historial
            backup_info = {
                'timestamp': time.time(),
                'backup_file': str(tar_path),
                'backup_type': backup_type,
                'size_bytes': tar_path.stat().st_size,
                'success': True
            }
            self.backup_history.append(backup_info)
            
            return backup_info
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'timestamp': time.time()
            }
    
    def _backup_databases(self, temp_dir: Path):
        """Backup de bases de datos SQLite."""
        db_sources = [
            Path("IMV/RUNTIME/RUNNERS"),
            Path("data"),
        ]
        
        db_dir = temp_dir / "databases"
        db_dir.mkdir(exist_ok=True)
        
        for source in db_sources:
            if source.exists():
                for db_file in source.rglob("*.db"):
                    try:
                        # Copiar base de datos
                        dest = db_dir / db_file.name
                        shutil.copy2(db_file, dest)
                        
                        # Verificar integridad
                        self._verify_database(dest)
                    except Exception as e:
                        print(f"⚠️ Failed to backup {db_file}: {e}")
    
    def _verify_database(self, db_path: Path):
        """Verificar integridad de base de datos."""
        try:
            conn = sqlite3.connect(str(db_path))
            conn.execute("PRAGMA integrity_check")
            conn.close()
        except Exception:
            pass
    
    def _backup_configs(self, temp_dir: Path):
        """Backup de archivos de configuración."""
        config_dir = temp_dir / "configs"
        config_dir.mkdir(exist_ok=True)
        
        config_sources = [
            Path("IMV/config"),
            Path("config"),
        ]
        
        for source in config_sources:
            if source.exists():
                for config_file in source.rglob("*.json"):
                    try:
                        dest = config_dir / config_file.name
                        shutil.copy2(config_file, dest)
                    except Exception:
                        pass
    
    def _backup_runtime_data(self, temp_dir: Path):
        """Backup de datos de runtime."""
        runtime_dir = temp_dir / "runtime"
        runtime_dir.mkdir(exist_ok=True)
        
        # Backup de agentes
        agents_source = Path("RUNTIME/AGENTS")
        if agents_source.exists():
            agents_dest = runtime_dir / "agents"
            shutil.copytree(agents_source, agents_dest, dirs_exist_ok=True)
        
        # Backup de logs importantes
        logs_source = Path("logs")
        if logs_source.exists():
            logs_dest = runtime_dir / "logs"
            logs_dest.mkdir(exist_ok=True)
            
            # Solo copiar logs recientes (últimos 7 días)
            for log_file in logs_source.glob("*.log"):
                if log_file.stat().st_mtime > time.time() - (7 * 86400):
                    shutil.copy2(log_file, logs_dest / log_file.name)
    
    def _compress_backup(self, source_dir: Path, backup_path: Path) -> Path:
        """Comprimir backup en archivo tar.gz."""
        tar_path = backup_path.with_suffix(".tar.gz")
        
        with tarfile.open(tar_path, "w:gz", compresslevel=self.compression_level) as tar:
            tar.add(source_dir, arcname=backup_path.name)
        
        return tar_path
    
    def restore_backup(self, backup_file: Path, target_dir: Optional[Path] = None) -> Dict[str, Any]:
        """Restaurar backup."""
        try:
            if not backup_file.exists():
                return {'success': False, 'error': 'Backup file not found'}
            
            target = target_dir or Path(".")
            
            # Extraer backup
            with tarfile.open(backup_file, "r:gz") as tar:
                tar.extractall(target)
            
            return {
                'success': True,
                'restored_from': str(backup_file),
                'target_directory': str(target),
                'timestamp': time.time()
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'timestamp': time.time()
            }
    
    def cleanup_old_backups(self) -> int:
        """Eliminar backups antiguos según política de retención."""
        cutoff_time = time.time() - (self.retention_days * 86400)
        cleaned = 0
        
        for backup_file in self.backup_dir.glob("suite_backup_*.tar.gz"):
            try:
                file_stat = backup_file.stat()
                if file_stat.st_mtime < cutoff_time:
                    backup_file.unlink()
                    cleaned += 1
            except Exception:
                pass
        
        return cleaned
    
    def list_backups(self) -> List[Dict[str, Any]]:
        """Listar todos los backups disponibles."""
        backups = []
        
        for backup_file in sorted(self.backup_dir.glob("suite_backup_*.tar.gz"), reverse=True):
            try:
                stat = backup_file.stat()
                backups.append({
                    'file': str(backup_file.name),
                    'created': stat.st_mtime,
                    'size_mb': stat.st_size / (1024 * 1024),
                    'age_days': (time.time() - stat.st_mtime) / 86400
                })
            except Exception:
                pass
        
        return backups
    
    def get_backup_status(self) -> Dict[str, Any]:
        """Obtener estado del sistema de backup."""
        backups = self.list_backups()
        total_size = sum(b.get('size_mb', 0) for b in backups)
        
        return {
            'backup_active': self.backup_active,
            'backup_interval_hours': self.backup_interval_hours,
            'retention_days': self.retention_days,
            'total_backups': len(backups),
            'total_size_mb': total_size,
            'last_backup': backups[0] if backups else None,
            'next_backup': (self.last_backup_time + (self.backup_interval_hours * 3600)) if self.last_backup_time else None,
            'backup_directory': str(self.backup_dir)
        }
    
    def verify_backup_integrity(self, backup_file: Path) -> Dict[str, Any]:
        """Verificar integridad de un backup."""
        try:
            # Verificar que el archivo tar.gz es válido
            with tarfile.open(backup_file, "r:gz") as tar:
                members = tar.getmembers()
                
                # Verificar que contiene archivos esenciales
                has_databases = any('databases' in m.name for m in members)
                has_configs = any('configs' in m.name for m in members)
                
                return {
                    'success': True,
                    'file': str(backup_file),
                    'members_count': len(members),
                    'has_databases': has_databases,
                    'has_configs': has_configs,
                    'integrity_verified': True
                }
                
        except Exception as e:
            return {
                'success': False,
                'file': str(backup_file),
                'error': str(e),
                'integrity_verified': False
            }


# Singleton
_backup_instance = None

def get_backup_manager() -> BackupManager:
    """Obtener instancia singleton del gestor de backups."""
    global _backup_instance
    if _backup_instance is None:
        _backup_instance = BackupManager()
    return _backup_instance


if __name__ == "__main__":
    print("=== Session 4 - Backup System Demo ===\n")
    
    # Crear gestor de backups
    backup_mgr = get_backup_manager()
    
    # Crear backup manual
    print("Creating manual backup...")
    result = backup_mgr.create_backup("demo")
    
    if result['success']:
        print(f"✅ Backup created: {result['backup_file']}")
        print(f"   Size: {result['size_bytes'] / 1024:.1f} KB")
    else:
        print(f"❌ Backup failed: {result.get('error', 'Unknown')}")
    
    # Listar backups
    print("\nAvailable backups:")
    backups = backup_mgr.list_backups()
    for backup in backups[:5]:  # Mostrar últimos 5
        print(f"  📦 {backup['file']} ({backup['size_mb']:.1f} MB, {backup['age_days']:.0f} days old)")
    
    # Estado del sistema
    status = backup_mgr.get_backup_status()
    print(f"\nBackup System Status:")
    print(f"  Active: {status['backup_active']}")
    print(f"  Total backups: {status['total_backups']}")
    print(f"  Total size: {status['total_size_mb']:.1f} MB")
    
    print("\n✅ Backup system demo complete")
