#!/usr/bin/env python3
"""Script para ejecutar Phase 2 tests y mostrar resultados"""

import sys
import os
import subprocess

def main():
    print('=== EJECUTANDO PHASE 2 TESTS ===')
    
    # Configurar PYTHONPATH
    lang_ide_path = '/media/Personal/ESPACIO_LACHO/suite01-04-26-10-05/TRABAJO_COMPRIMIDO_INTERNO/LANG_DESIGN_IDE_v0.1.0'
    sys.path.insert(0, lang_ide_path)
    
    # Cambiar al directorio correcto
    os.chdir(lang_ide_path)
    
    print(f'Directorio actual: {os.getcwd()}')
    print(f'PYTHONPATH: {lang_ide_path}')
    
    # Ejecutar pytest
    print('\n=== EJECUTANDO PYTEST ===')
    try:
        result = subprocess.run([
            'python3', '-m', 'pytest', 
            'TESTS/unit/test_scanner.py', 
            'TESTS/unit/test_graph.py', 
            '-v', '--tb=short'
        ], capture_output=True, text=True, cwd=lang_ide_path)
        
        print('STDOUT:')
        print(result.stdout)
        
        if result.stderr:
            print('STDERR:')
            print(result.stderr)
        
        print(f'Return code: {result.returncode}')
        
        if result.returncode == 0:
            print('\n🎯 **TESTS PASADOS EXITOSAMENTE**')
        else:
            print('\n⚠️ **PROBLEMAS EN LOS TESTS**')
            
    except Exception as e:
        print(f'Error ejecutando pytest: {e}')
    
    # Verificar imports manualmente
    print('\n=== VERIFICACIÓN MANUAL DE IMPORTS ===')
    try:
        from TOOLS.scanner import Scanner, ScanResult, ScanMode
        print('✅ Scanner imports OK')
        print(f'  Scanner: {Scanner}')
        print(f'  ScanResult: {ScanResult}')
        print(f'  ScanMode: {ScanMode}')
    except Exception as e:
        print(f'❌ Scanner import error: {e}')
    
    try:
        from TOOLS.graph import LangGraph, GraphNode, GraphEdge, GraphAnalyzer
        print('✅ Graph imports OK')
        print(f'  LangGraph: {LangGraph}')
        print(f'  GraphNode: {GraphNode}')
        print(f'  GraphEdge: {GraphEdge}')
        print(f'  GraphAnalyzer: {GraphAnalyzer}')
    except Exception as e:
        print(f'❌ Graph import error: {e}')

if __name__ == '__main__':
    main()
