# Context_Fork.md
## Contexto de Forks en DIRIME

### Propósito
Documentar las diferentes versiones y variantes del sistema DIRIME/IMV.

### Estructura de Forks

#### 1. docs-global/
**Origen:** `docs-global/DATA_DOCS_ORGANIZADO/04_PROYECTO/GENESIS_PROJECT/DIRIME ACTUAL/`
**Estado:** Versión extendida de desarrollo
**Contenido:**
- IMV/ con 6189+ archivos
- Múltiples variantes de tests (test_scalar_s_v1, v2, v2_detalle, v2_full, final)
- Módulos adicionales: adapters/, libraries/, db/, interface/
- Características: Anexo + Mejora del SUITE_ZZZ

**Diferencias clave vs SUITE_ZZZ:**
- +332 archivos Python
- Tests scalar_s múltiples versiones
- main.py (24KB - mismo tamaño, contenido a verificar)
- Estructura más completa

#### 2. v2/
**Propósito:** Versiones mejoradas y optimizadas
**Contenido:**
- test_scalar_s_v2.py
- test_scalar_s_v2_detalle.py
- test_scalar_s_v2_full.py
- test_scalar_s_final.py
- test_grammar.py

**Estado:** Tests mejorados para scalar_s v2

#### 3. legacy/
**Propósito:** Versiones anteriores históricas
**Estado:** Vacío - listo para archivar versiones obsoletas

### Jerarquía Funcional
```
DIRIME/
├── Sources/          → Versión estable (SUITE_ZZZ)
├── Forks/
│   ├── docs-global/  → Versión extendida (docs-global)
│   ├── v2/          → Versiones mejoradas
│   └── legacy/      → Versiones históricas
└── Docs/            → Documentación técnica
```

### Relación con LACHO
DIRIME es el OS de LACHO - el núcleo operativo sobre el cual se ejecuta el framework de lenguaje LACHO.

### Relación con ELPULSAR
DIRIME alimenta ELPULSAR_app (elpulsar.app) con capacidades de procesamiento IMV.

---
Fecha: 2026-04-05
Estado: Estructura híbrida implementada
