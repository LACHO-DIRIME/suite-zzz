#!/usr/bin/env python3
"""Script para verificar clases y ejecutar graph analysis"""

import sys
import os

# Agregar el path del LANG_IDE
sys.path.insert(0, '/media/Personal/ESPACIO_LACHO/suite01-04-26-10-05/TRABAJO_COMPRIMIDO_INTERNO/LANG_DESIGN_IDE_v0.1.0')

import TOOLS.graph.graph as m

def main():
    print('=== VERIFICACIÓN DE CLASES GRAPH ===')
    
    # Auto-detectar clase principal
    clases = [c for c in dir(m) if not c.startswith('_') and isinstance(getattr(m, c), type)]
    print('clases disponibles:', clases)
    
    # Seleccionar la clase principal (LangGraph o Graph)
    clase_principal = None
    for clase in clases:
        if 'Graph' in clase and clase != 'GraphNode' and clase != 'GraphEdge':
            clase_principal = clase
            break
    
    if not clase_principal:
        print('ERROR: No se encontró clase principal de grafo')
        return
    
    print(f'usando clase principal: {clase_principal}')
    
    # Crear instancia
    ClaseGrafo = getattr(m, clase_principal)
    g = ClaseGrafo()
    
    # Agregar nodos
    print('\n=== AGREGANDO NODOS ===')
    g.add_node('10197216LCH')
    print('nodo 10197216LCH agregado')
    g.add_node('10197210DRM')
    print('nodo 10197210DRM agregado')
    g.add_node('10197216KLL')
    print('nodo 10197216KLL agregado')
    
    # Agregar aristas
    print('\n=== AGREGANDO ARISTAS ===')
    g.add_edge('10197216LCH', '10197210DRM')
    print('arista 10197216LCH -> 10197210DRM agregada')
    g.add_edge('10197210DRM', '10197216KLL')
    print('arista 10197210DRM -> 10197216KLL agregada')
    
    # Analizar
    print('\n=== ANÁLISIS DEL GRAFO ===')
    metrics = g.analyze()
    print('metrics:', metrics)
    
    # Verificar resultados esperados
    print('\n=== VERIFICACIÓN DE RESULTADOS ===')
    expected_nodes = 3
    expected_edges = 2
    expected_cycles = False
    
    actual_nodes = metrics.get('node_count', 0)
    actual_edges = metrics.get('edge_count', 0)
    actual_cycles = metrics.get('has_cycle', True)
    
    print(f'node_count: {actual_nodes} (expected: {expected_nodes}) {"✅" if actual_nodes == expected_nodes else "❌"}')
    print(f'edge_count: {actual_edges} (expected: {expected_edges}) {"✅" if actual_edges == expected_edges else "❌"}')
    print(f'has_cycle: {actual_cycles} (expected: {expected_cycles}) {"✅" if actual_cycles == expected_cycles else "❌"}')
    
    if actual_nodes == expected_nodes and actual_edges == expected_edges and actual_cycles == expected_cycles:
        print('\n🎯 **GRAFO FUNCIONANDO CORRECTAMENTE**')
    else:
        print('\n⚠️ **PROBLEMAS DETECTADOS EN EL GRAFO**')

if __name__ == '__main__':
    main()
