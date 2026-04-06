# file_test_integration_onchain.md
## 🔗 INTERSECCIÓN ON-CHAIN: test_integration.py (LANG_IDE_DESIGN ↔ DIRIME)

### Tipo de Vínculo
**Test de Integración** entre LANG_IDE_DESIGN y DIRIME/IMV

### Archivo Vinculante
**Nombre:** `test_integration.py`
**Ubicación:** `LANG_IDE_DESIGN/SOURCES/TESTS/test_integration.py`

### Descripción
Este archivo valida la integración entre:
- **LANG_IDE_DESIGN** (IDE de diseño de lenguaje)
- **DIRIME/IMV** (motor de procesamiento)

Comprueba que el código/gramática generada por el IDE funciona correctamente en el motor DIRIME.

### Dependencias
```
LANG_IDE_DESIGN (genera código)
    ↓ test_integration.py valida
DIRIME/IMV/core/ (motor ejecuta)
    ↓ resultados
Test pass/fail
```

### Función del Test
- Generar gramática LACHO vía IDE
- Ejecutar en motor DIRIME/IMV
- Validar resultados
- Verificar compatibilidad

### Estado
- ✅ Test existe en LANG_IDE_DESIGN/TESTS/
- ✅ Referencia en LANG_IDE_DESIGN/Docs/IDE_Specification.md
- ✅ Conexión con DIRIME/IMV establecida

### Referencias Cruzadas
- `Working/DIRIME/IMV/core/`
- `Working/LANG_IDE_DESIGN/SOURCES/CORE/`
- `Working/LANG_IDE_DESIGN/Docs/IDE_Specification.md`

---
Fecha: 2026-04-05
Tipo: INTERSECCIÓN ON-CHAIN (Test de Integración)
Estado: Operativo
