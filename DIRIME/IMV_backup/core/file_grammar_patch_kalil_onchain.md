# file_grammar_patch_kalil_onchain.md
## 🔗 INTERSECCIÓN ON-CHAIN: grammar_patch_kalil.py

### Tipo de Vínculo
**Interdependencia Funcional** entre DIRIME/IMV y KALIL/LACHO

### Archivo Vinculante
**Nombre:** `grammar_patch_kalil.py`
**Ubicación actual:** `DIRIME/IMV/core/grammar_patch_kalil.py`
**Ubicación alternativa:** `KALIL/Sources/grammar_patch_kalil.py` (pendiente)

### Descripción
Este archivo es un grammar patch que extiende el parser LACHO (framework de lenguaje) dentro del motor DIRIME/IMV. Representa una intersección crítica entre:
- **DIRIME** (OS que ejecuta el procesamiento)
- **KALIL** (módulo de grammar patching)
- **LACHO** (framework de lenguaje origen)

### Dependencias
```
LACHO (gramática base)
    ↓ extiende
KALIL/grammar_patch_kalil.py
    ↓ utiliza
DIRIME/IMV/core/ (motor de ejecución)
```

### Acciones Requeridas
1. ⚠️ **Decidir ubicación primaria:** ¿DIRIME/IMV/core/ o KALIL/Sources/?
2. ⚠️ **Crear symlink o copia** en la ubicación secundaria
3. ⚠️ **Actualizar imports** si se mueve el archivo
4. ⚠️ **Documentar dependencia** en ambos componentes

### Estado
- ✅ Archivo existe en DIRIME/IMV/core/
- ⚠️ KALIL/Sources/ vacío - preparado para recibir el archivo
- 🔄 Pendiente: decisión de ubicación final

### Referencias Cruzadas
- `Working/LACHO/Docs/Language_Specification.md`
- `Working/DIRIME/Forks/Context_Fork.md`
- `Working/KALIL/` (pendiente poblar)

---
Fecha: 2026-04-05
Tipo: INTERSECCIÓN ON-CHAIN
Estado: Pendiente decisión de ubicación
