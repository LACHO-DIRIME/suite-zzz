#!/usr/bin/env python3
"""
Session 5 - S2: Dashboard Runner
Script para iniciar el dashboard web de SUITE SOBERANA.

Sprint 5 Session 2 - Task S5-S2-10
"""

import sys
import os
import argparse
from pathlib import Path

# Add parent directory to path
BASE_DIR = Path(__file__).parent.parent
sys.path.insert(0, str(BASE_DIR))

def check_dependencies():
    """Verificar que Flask está instalado."""
    try:
        import flask
        print(f"✅ Flask {flask.__version__} detectado")
        return True
    except ImportError:
        print("❌ Flask no encontrado. Instalando...")
        import subprocess
        subprocess.check_call([sys.executable, "-m", "pip", "install", "flask", "--quiet"])
        print("✅ Flask instalado")
        return True

def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(description="SUITE SOBERANA Dashboard")
    parser.add_argument("--port", type=int, default=5000, help="Puerto (default: 5000)")
    parser.add_argument("--host", type=str, default="127.0.0.1", help="Host (default: 127.0.0.1)")
    return parser.parse_args()

def main():
    """Iniciar el dashboard."""
    args = parse_args()
    
    print("🛡️ SUITE SOBERANA Dashboard Runner")
    print("=" * 50)
    
    # Verificar dependencias
    check_dependencies()
    
    # Importar Flask y app
    from flask import Flask
    from dashboard.app import app
    
    print(f"🚀 Iniciando servidor en {args.host}:{args.port}...")
    print()
    
    # Iniciar Flask con los argumentos proporcionados
    app.run(
        host=args.host,
        port=args.port,
        debug=False,
        threaded=False,
        use_reloader=False
    )

if __name__ == "__main__":
    main()
