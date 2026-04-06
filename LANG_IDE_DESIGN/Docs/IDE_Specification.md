# IDE Specification
## LANG_IDE_DESIGN - IDE de Diseño de Lenguaje

### Versión
IDE Version: v0.1.0
Fecha: 2026-04-05
Estado: Production Ready

### Propósito
Entorno de Desarrollo Integrado (IDE) para el diseño, desarrollo y testing del framework de lenguaje LACHO y sus extensiones.

### Estructura

#### 1. main.py
**Ubicación:** `Working/LANG_IDE_DESIGN/Sources/main.py`
**Función:** Entry point del IDE
**Características:**
- Interfaz de línea de comandos
- Gestión de proyectos de lenguaje
- Integración con DIRIME/IMV

#### 2. CORE/
**Ubicación:** `Working/LANG_IDE_DESIGN/Sources/CORE/`
**Contenido:**
- Motor de análisis léxico
- Parser de gramática LACHO
- Generador de código
- Validador semántico

#### 3. TOOLS/
**Ubicación:** `Working/LANG_IDE_DESIGN/Sources/TOOLS/`
**Contenido:**
- Generadores de lexers/parsers
- Visualizadores de AST
- Depuradores de gramática
- Profilers de rendimiento

#### 4. TESTS/
**Ubicación:** `Working/LANG_IDE_DESIGN/Sources/TESTS/`
**Contenido:**
- Tests unitarios del IDE
- Tests de integración con LACHO
- Tests de regresión

#### 5. Demostraciones (demo_*.py)
**Cantidad:** 8 archivos de demo
**Contenido:**
- demo_lexer.py - Análisis léxico
- demo_parser.py - Parsing de gramática
- demo_codegen.py - Generación de código
- demo_validator.py - Validación semántica
- demo_integration.py - Integración completa
- demo_chcl.py - Procesamiento CHCL
- demo_lacho.py - Procesamiento LACHO
- demo_full.py - Demo completo del IDE

### Integración con DIRIME/IMV
```
LANG_IDE_DESIGN (IDE)
    ↓ Genera código/gramática
DIRIME/IMV/core/grammar_patch_kalil.py
    ↓ Aplica procesamiento
LACHO Framework
    ↓ Utiliza
ELPULSAR_app (UI)
```

### Uso
```bash
# Iniciar IDE
cd Working/LANG_IDE_DESIGN/Sources/
python main.py

# Ejecutar demo
python demo_full.py
```

### Dependencias
- Python 3.8+
- Integración con DIRIME/IMV para testing
- Acceso a glosario LACHO

### Documentación Adicional
- `README.md` - Overview del IDE
- `CHANGELOG.md` - Historial de cambios
- `REPORTS_*.md` - Reportes de análisis

---
Fecha: 2026-04-05
Versión: v0.1.0
Estado: Especificación del IDE completa
