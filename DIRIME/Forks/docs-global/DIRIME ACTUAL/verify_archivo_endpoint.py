#!/usr/bin/env python3
"""Script para verificar endpoint /archivo en 10197210DRM IMV"""

import sys
import os

# Configurar paths
base_path = '/media/Personal/ESPACIO_LACHO/suite01-04-26-10-05/TRABAJO_COMPRIMIDO_INTERNO/10197210DRM ACTUAL'
sys.path.insert(0, base_path)

def main():
    print('=== VERIFICACIÓN ENDPOINT /ARCHIVO ===')
    
    try:
        from IMV.api.notaria_router import router
        print('✅ Router importado correctamente')
        
        # Obtener rutas
        routes = []
        for route in router.routes:
            if hasattr(route, 'path'):
                routes.append(route.path)
            elif hasattr(route, 'path_format'):
                routes.append(route.path_format)
        
        print('Rutas disponibles:')
        for route in sorted(routes):
            print(f'  {route}')
        
        # Verificar /archivo
        archivo_routes = [r for r in routes if 'archivo' in r]
        print(f'\nRutas con "archivo": {archivo_routes}')
        
        if '/api/notaria/archivo' in routes:
            print('✅ OK: /api/notaria/archivo encontrado')
        elif '/archivo' in routes:
            print('✅ OK: /archivo encontrado')
        else:
            print('❌ ERROR: /archivo no encontrado')
            
        # Verificar otras rutas importantes
        important_routes = ['/api/notaria/archivo', '/archivo', '/api/notaria/scalar-s', '/scalar-s']
        for route in important_routes:
            if route in routes:
                print(f'✅ {route} disponible')
            else:
                print(f'❌ {route} no encontrado')
                
    except Exception as e:
        print(f'❌ Error importando router: {e}')
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()
