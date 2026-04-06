# file_test_cookie_dog_integration_onchain.md
## 🔗 INTERSECCIÓN ON-CHAIN: test_cookie_dog_integration.py

### Tipo de Vínculo
**Test de Integración** entre LAST_DINNER y COOKIE_DOG

### Archivo Vinculante
**Nombre:** `test_cookie_dog_integration.py`
**Ubicación actual:** `LAST_DINNER/Sources/test_cookie_dog_integration.py`

### Descripción
Este archivo es un test que valida la integración entre:
- **LAST_DINNER** (protocolo de comunicación)
- **COOKIE_DOG** (protocolo de seguridad)

Valida que las sesiones de LAST_DINNER sean correctamente verificadas por COOKIE_DOG.

### Dependencias
```
LAST_DINNER/protocol.py
    ↓ utiliza para validación
COOKIE_DOG/validator.py
    ↓ testea
LAST_DINNER/test_cookie_dog_integration.py
```

### Función del Test
- Verifica validación de tokens COOKIE_DOG en sesiones LAST_DINNER
- Comprueba integridad de mensajes
- Valida autenticación de origen/destino

### Estado
- ✅ Archivo existe en LAST_DINNER/Sources/
- ✅ Referencia documentada en LAST_DINNER/Docs/Protocol_Specification.md
- ✅ COOKIE_DOG/Docs/Security_Protocol_Specification.md menciona integración

### Referencias Cruzadas
- `Working/LAST_DINNER/Docs/Protocol_Specification.md`
- `Working/COOKIE_DOG/Docs/Security_Protocol_Specification.md`
- `Working/COOKIE_DOG/Sources/` (especificaciones de seguridad)

---
Fecha: 2026-04-05
Tipo: INTERSECCIÓN ON-CHAIN (Test de Integración)
Estado: Documentado y operativo
