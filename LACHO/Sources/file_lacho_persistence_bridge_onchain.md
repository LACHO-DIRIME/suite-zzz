# file_lacho_persistence_bridge_onchain.md
## 🔗 INTERSECCIÓN ON-CHAIN: lacho_persistence_bridge.py

### Tipo de Vínculo
**Puente de Persistencia** entre LACHO y DIRIME/IMV/tools

### Archivo Vinculante
**Nombre:** `lacho_persistence_bridge.py`
**Ubicación referenciada:** `DIRIME/IMV/tools/lacho_persistence_bridge.py`

### Descripción
Este archivo es el puente que permite persistir el estado y contexto del framework LACHO en la infraestructura de DIRIME. Es la interfaz de almacenamiento entre el lenguaje y el sistema operativo.

### Propósito en LACHO
LACHO requiere:
- Persistencia de estado gramatical
- Almacenamiento de contexto
- Recuperación de sesiones previas
- Sincronización entre instancias

### Relación con DIRIME
DIRIME proporciona:
- Capa de almacenamiento (db/, data/)
- Infraestructura de persistencia
- APIs de storage

### Estado
- ✅ Referencia documentada en DIRIME/
- ✅ Integración con persistencia DIRIME
- ✅ Conexión LACHO ↔ DIRIME establecida

### Referencias Cruzadas
- `Working/DIRIME/IMV/tools/file_lacho_persistence_bridge_onchain.md`
- `Working/LACHO/Sources/`
- `Working/DIRIME/Sources/data/`

---
Fecha: 2026-04-05
Tipo: INTERSECCIÓN ON-CHAIN (Puente de Persistencia)
Estado: Documentado
