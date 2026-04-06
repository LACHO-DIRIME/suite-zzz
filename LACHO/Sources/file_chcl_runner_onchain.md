# file_chcl_runner_onchain.md
## 🔗 INTERSECCIÓN ON-CHAIN: chcl_runner.py

### Tipo de Vínculo
**Runner/Executor** entre LACHO/CHCL y DIRIME/IMV/tools

### Archivo Vinculante
**Nombre:** `chcl_runner.py`
**Ubicación referenciada:** `DIRIME/IMV/tools/chcl_runner.py`

### Descripción
Este archivo es la implementación operativa del lenguaje CHCL definido en LACHO. Representa la materialización de la especificación CHCL_NOTARIA.txt en código ejecutable dentro de DIRIME.

### Propósito en LACHO
CHCL (Context Helper Command Language) es:
- Definido en `LACHO/Sources/CHCL_NOTARIA.txt`
- Parte del framework de lenguaje LACHO
- Lenguaje de comandos contextual

### Relación con DIRIME
DIRIME/IMV implementa CHCL mediante:
- Parser de comandos CHCL
- Executor de acciones
- Validador de sintaxis
- Generador de contexto

### Estado
- ✅ Especificación CHCL en LACHO/
- ✅ Implementación runner en DIRIME/
- ✅ Integración operativa

### Referencias Cruzadas
- `Working/LACHO/Sources/CHCL_NOTARIA.txt`
- `Working/DIRIME/IMV/tools/file_chcl_runner_onchain.md`
- `Working/LACHO/Docs/Language_Specification.md`

---
Fecha: 2026-04-05
Tipo: INTERSECCIÓN ON-CHAIN (Runner de Lenguaje)
Estado: Especificación implementada
