# Language Specification
## LACHO Framework - Especificación del Lenguaje ORIGEN

### Versión
Framework Version: 1.0
Fecha: 2026-04-05
Estado: Production Ready

### Propósito
Framework de lenguaje especializado para procesamiento contextual y semántico en el ecosistema DIRIME/ELPULSAR.

### CHCL - Context Helper Command Language

#### Definición
CHCL es el lenguaje de comandos contextual que permite la interacción estructurada con el motor DIRIME/IMV.

#### Archivo Principal
**Ubicación:** `Working/LACHO/Sources/CHCL_NOTARIA.txt`
**Formato:** Texto especificación LACHO
**Integración:** `DIRIME/IMV/tools/chcl_runner.py`

#### Características
- Comandos contextuales
- Parámetros tipados
- Validación semántica
- Enrutamiento automático

### Glosario LACHO

#### Ubicación
`Working/LACHO/Sources/GLOSSARY/`

#### Contenido
- Términos especializados trilingües (ES/EN/ZH)
- Definiciones contextuales
- Relaciones semánticas
- Uso en CORPUS IMV

#### Integración
El glosario alimenta el sistema RAG de DIRIME/IMV para:
- Procesamiento de lenguaje natural
- Generación de contexto
- Validación semántica

### Taxonomía Gramatical

#### Ubicación
`Working/LACHO/Sources/TAXONOMIA_GRAMATICA/`

#### Componentes
- Reglas gramaticales formales
- Estructuras sintácticas
- Patrones de reconocimiento
- Gramática LACHO

### Grammar Patch KALIL

#### Ubicación Actual
`DIRIME/IMV/core/grammar_patch_kalil.py`

#### Función
Extensión del parser LACHO que corrige y mejora el procesamiento gramatical.

#### Integración DIRIME
```python
from DIRIME.IMV.core.grammar_patch_kalil import GrammarPatchKalil

patch = GrammarPatchKalil()
patched_text = patch.apply(original_text)
```

### Uso en ELPULSAR
LACHO se utiliza en ELPULSAR_app para:
- Procesamiento de consultas de usuario
- Generación de respuestas contextuales
- Validación de comandos

### Referencias
- `Working/LACHO/Forks/Context_Fork.md`
- `DIRIME/IMV/core/language_routing.py`
- `DIRIME/IMV/tools/chcl_runner.py`

---
Fecha: 2026-04-05
Versión: 1.0
Estado: Especificación de lenguaje completa
