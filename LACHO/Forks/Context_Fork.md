# Context_Fork.md
## Contexto de LACHO - Framework de Lenguaje ORIGEN

### Propósito
Documentar el framework de lenguaje LACHO, su taxonomía, gramática y glosario. LACHO es el origen del lenguaje especializado utilizado por DIRIME y ELPULSAR.

### Estructura de Forks

#### 1. docs-global/
**Origen:** `docs-global/DATA_DOCS_ORGANIZADO/02_LENGUAJE/`
**Estado:** Taxonomía y glosario completo
**Contenido:**
- CHCL_NOTARIA.txt - Especificaciones CHCL
- GLOSSARY/ - Glosario de términos
- LACHO_FILES/ - Archivos de referencia
- TAXONOMIA_GRAMATICA/ - Estructura gramatical

#### 2. legacy/
**Propósito:** Versiones anteriores de taxonomía
**Estado:** Vacío - listo para archivar versiones obsoletas

### Jerarquía Funcional
```
LACHO/                    # Framework de lenguaje ORIGEN
├── Sources/              # Taxonomía y glosario
│   ├── CHCL_NOTARIA.txt  # Especificaciones CHCL
│   ├── GLOSSARY/         # Glosario de términos
│   ├── LACHO_FILES/      # Archivos de referencia
│   └── TAXONOMIA_GRAMATICA/  # Estructura gramatical
├── Forks/
│   ├── docs-global/      # Taxonomía completa
│   └── legacy/           # Versiones históricas
└── Docs/                 # Documentación del framework
```

### Relación con DIRIME
DIRIME (OS de LACHO) implementa el framework LACHO a través de:
- `DIRIME/IMV/core/grammar_patch_kalil.py` - Grammar patch
- `DIRIME/IMV/core/language_routing.py` - Enrutamiento de lenguaje

### Relación con KALIL
KALIL es el grammar patch que extiende LACHO:
- `KALIL/` - Preparado para recibir grammar_patch_kalil.py desde DIRIME/IMV/core/

### Componentes Principales

#### CHCL (Context Helper Command Language)
- **Archivo:** `CHCL_NOTARIA.txt`
- **Función:** Lenguaje de comandos contextual
- **Integración:** Usado por DIRIME/IMV/tools/chcl_runner.py

#### Glosario
- **Ubicación:** `GLOSSARY/`
- **Contenido:** Términos especializados en español, inglés, chino
- **Uso:** Referencia para RAG y procesamiento IMV

#### Taxonomía Gramatical
- **Ubicación:** `TAXONOMIA_GRAMATICA/`
- **Contenido:** Reglas gramaticales del framework LACHO

### Integración con ELPULSAR
LACHO alimenta el procesamiento de lenguaje natural en ELPULSAR_app a través de DIRIME/IMV.

---
Fecha: 2026-04-05
Estado: Estructura Forks/ implementada, grammar_patch en DIRIME/IMV/core/
