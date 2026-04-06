#!/usr/bin/env python3
"""Script para ejecutar scanner del corpus 10197216LCH"""

from pathlib import Path
import sys
import os

# Agregar el path del LANG_IDE
sys.path.insert(0, '/media/Personal/ESPACIO_LACHO/suite01-04-26-10-05/TRABAJO_COMPRIMIDO_INTERNO/LANG_DESIGN_IDE_v0.1.0')

from TOOLS.scanner.scanner import Scanner

def main():
    # Configurar paths
    base_path = Path('/media/Personal/ESPACIO_LACHO/suite01-04-26-10-05')
    corpus_path = base_path / 'TRABAJO_COMPRIMIDO_INTERNO/SEUDOCODIGO/_lawcode/LAWSCODEWORLDWIDEWEB/AXIS SINTATICA/10197216LCH'
    
    print('=== VERIFICACIÓN DEL CORPUS 10197216LCH ===')
    print(f'corpus exists: {corpus_path.exists()}')
    print(f'corpus path: {corpus_path}')
    
    if corpus_path.exists():
        items = list(corpus_path.iterdir())
        print(f'corpus items: {len(items)}')
        print('primer 8 items:')
        for i, item in enumerate(items[:8]):
            print(f'  {i+1}. {item.name}')
        
        # Ejecutar scanner
        print('\n=== EJECUTANDO SCANNER ===')
        s = Scanner()
        result = s.scan(str(corpus_path), mode='LEXICAL')
        
        print(f'type result: {type(result)}')
        print('result:')
        for key, value in result.items():
            if isinstance(value, list):
                print(f'  {key}: {len(value)} items')
                if value and len(value) <= 5:
                    print(f'    {value}')
                elif value:
                    print(f'    primeros 5: {value[:5]}')
            else:
                print(f'  {key}: {value}')
    else:
        print('ERROR: Corpus path no existe')

if __name__ == '__main__':
    main()
