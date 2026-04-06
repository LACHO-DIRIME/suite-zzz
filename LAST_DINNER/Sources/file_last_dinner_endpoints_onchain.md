# file_last_dinner_endpoints_onchain.md
## 🔗 INTERSECCIÓN ON-CHAIN: last_dinner_endpoints.py

### Tipo de Vínculo
**Endpoints API** entre LAST_DINNER y ELPULSAR_app

### Archivo Vinculante
**Nombre:** `last_dinner_endpoints.py`
**Ubicación actual:** `LAST_DINNER/Sources/last_dinner_endpoints.py`

### Descripción
Este archivo define los endpoints API que conectan:
- **LAST_DINNER** (protocolo de comunicación backend)
- **ELPULSAR_app** (aplicación web frontend)

Es la interfaz de red entre el protocolo y la aplicación web.

### Dependencias
```
ELPULSAR_app (frontend)
    ↓ HTTP/WebSocket
LAST_DINNER/Sources/last_dinner_endpoints.py (API layer)
    ↓
LAST_DINNER/protocol.py (protocolo)
```

### Endpoints Definidos
- `/last_dinner/init` - Inicialización de sesión
- `/last_dinner/validate` - Validación de mensajes
- `/last_dinner/close` - Cierre de sesión
- Integración con COOKIE_DOG para seguridad

### Estado
- ✅ Archivo existe en LAST_DINNER/Sources/
- ✅ Referencia en LAST_DINNER/Docs/Protocol_Specification.md
- ✅ ELPULSAR_app utiliza estos endpoints

### Referencias Cruzadas
- `Working/ELPULSAR_app/Sources/index.html`
- `Working/ELPULSAR_app/Docs/Application_Specification.md`
- `Working/LAST_DINNER/Docs/Protocol_Specification.md`

---
Fecha: 2026-04-05
Tipo: INTERSECCIÓN ON-CHAIN (API Endpoints)
Estado: Operativo
