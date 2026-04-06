# file_elpulsar_capa_b_onchain.md
## 🔗 INTERSECCIÓN ON-CHAIN: CAPA_B/elpulsar/

### Tipo de Vínculo
**Subsistema Integrado** entre DIRIME (CAPA_B) y ELPULSAR

### Archivos Vinculantes
**Directorio:** `DIRIME ACTUAL/CAPA_B/elpulsar/`
**Contenido:**
- `elpulsarapp/mcp.html` - Frontend MCP
- `elpulsarapp/index.html` - Frontend principal
- `core/resources.py` - Recursos backend
- `mcp-servers/elpulsar-mcp/server.py` - Servidor MCP

### Descripción
Este directorio representa la **Capa B de ELPULSAR** integrada dentro de DIRIME. Es una intersección arquitectónica donde:
- **DIRIME** proporciona la infraestructura (CAPA_B)
- **ELPULSAR** proporciona la aplicación y servicios

### Arquitectura de Capas
```
CAPA_A: ELPULSAR_app (Frontend web) ← en Working/ELPULSAR_app/
    ↓
CAPA_B: DIRIME/CAPA_B/elpulsar/ (Backend MCP + Frontend integrado)
    ↓
CAPA_C: DIRIME/IMV/ (Motor de procesamiento)
```

### Dependencias
- `DIRIME/CAPA_B/` - Infraestructura base
- `ELPULSAR/` - Aplicación y servicios
- `ELPULSAR_app/` - Frontend separado

### Acciones Requeridas
1. ⚠️ **Evaluar si mover** elpulsar/ desde DIRIME a ELPULSAR/Sources/
2. ⚠️ **Mantener compatibilidad** con estructura CAPA_B de DIRIME
3. ⚠️ **Documentar flujo** entre CAPA_B y ELPULSAR_app

### Estado
- ✅ Directorio existe en SUITE_ZZZ/DIRIME ACTUAL/CAPA_B/elpulsar/
- ⚠️ Pendiente: decisión de consolidación en Working/
- 🔄 Referencia documentada en Working/ELPULSAR/Docs/

### Referencias Cruzadas
- `Working/DIRIME/Forks/Context_Fork.md`
- `Working/ELPULSAR/Docs/Toolset_Specification.md`
- `Working/ELPULSAR_app/Docs/Application_Specification.md`

---
Fecha: 2026-04-05
Tipo: INTERSECCIÓN ON-CHAIN (Subsistema Arquitectónico)
Estado: Pendiente decisión de consolidación
