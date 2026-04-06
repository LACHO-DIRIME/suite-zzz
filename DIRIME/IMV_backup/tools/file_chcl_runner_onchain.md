# file_chcl_runner_onchain.md
## 🔗 INTERSECCIÓN ON-CHAIN: chcl_runner.py

### Tipo de Vínculo
**Runner/Executor** entre DIRIME/IMV/tools y LACHO/CHCL

### Archivo Vinculante
**Nombre:** `chcl_runner.py`
**Ubicación actual:** `DIRIME/IMV/tools/chcl_runner.py`

### Descripción
Este archivo es el ejecutor del lenguaje CHCL (Context Helper Command Language) que:
- **LACHO** define como especificación (CHCL_NOTARIA.txt)
- **DIRIME/IMV** implementa como runner ejecutable

Es la interfaz operativa entre la especificación de lenguaje y su ejecución.

### Dependencias
```
LACHO/Sources/CHCL_NOTARIA.txt (especificación)
    ↓ implementa
DIRIME/IMV/tools/chcl_runner.py (executor)
    ↓ ejecuta
DIRIME/IMV/core/ (motor de procesamiento)
```

### Función
- Parsear comandos CHCL
- Ejecutar acciones en DIRIME/IMV
- Validar sintaxis según especificación LACHO
- Retornar resultados contextuales

### Estado
- ✅ Archivo existe en DIRIME/IMV/tools/
- ✅ Especificación CHCL en LACHO/Sources/
- ✅ Integración operativa

### Referencias Cruzadas
- `Working/LACHO/Sources/CHCL_NOTARIA.txt`
- `Working/LACHO/Docs/Language_Specification.md`
- `Working/DIRIME/IMV/tools/`

---
Fecha: 2026-04-05
Tipo: INTERSECCIÓN ON-CHAIN (Runner de Lenguaje)
Estado: Operativo y documentado
