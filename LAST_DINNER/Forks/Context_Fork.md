# Context_Fork.md
## Contexto de LAST_DINNER - Protocolo de Comunicación

### Propósito
Documentar las versiones y variantes del protocolo LAST_DINNER para comunicación entre componentes del ecosistema LACHO/DIRIME/ELPULSAR.

### Estructura de Forks

#### 1. docs-global/
**Origen:** `docs-global/DATA_DOCS_ORGANIZADO/04_PROYECTO/GENESIS_PROJECT/LAST_DINNER/`
**Estado:** Versión documentada de desarrollo
**Contenido:**
- Protocolos y especificaciones
- Documentación de integración
- Casos de uso y ejemplos

#### 2. v2/ (si existe)
**Propósito:** Versiones mejoradas del protocolo
**Estado:** Por verificar - buscar variantes de protocol.py

#### 3. legacy/
**Propósito:** Versiones anteriores históricas del protocolo
**Estado:** Vacío - listo para archivar versiones obsoletas

### Jerarquía Funcional
```
LAST_DINNER/
├── Sources/          → Código funcional (protocol.py, endpoints, tests)
├── Forks/
│   ├── docs-global/  → Documentación extendida (docs-global)
│   ├── v2/          → Versiones mejoradas del protocolo (si existen)
│   └── legacy/      → Versiones históricas
└── Docs/            → Documentación técnica del protocolo
```

### Relación con DIRIME
LAST_DINNER es el protocolo de comunicación que utiliza DIRIME (OS de LACHO) para intercambiar información entre componentes.

### Relación con COOKIE_DOG
LAST_DINNER integra verificaciones de COOKIE_DOG (protocolo de seguridad) para validar sesiones.

### Archivos Principales
- `protocol.py` - Implementación del protocolo (6.9KB)
- `last_dinner_endpoints.py` - Endpoints API (1.3KB)
- `test_*.py` - Tests de integración (5 archivos)

### Integración ELPULSAR
El protocolo LAST_DINNER permite la comunicación entre el frontend ELPULSAR_app y el backend DIRIME/IMV.

---
Fecha: 2026-04-05
Estado: Estructura Forks/ implementada, pendiente poblar con variantes si existen
