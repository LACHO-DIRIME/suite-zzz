# Protocol Specification
## LAST_DINNER Protocol - Especificación Técnica

### Versión
Protocol Version: 1.0
Fecha: 2026-04-05
Estado: Production Ready

### Propósito
Protocolo de comunicación para el ecosistema LACHO/DIRIME/ELPULSAR. Facilita el intercambio de información entre componentes con verificación de integridad.

### Componentes Principales

#### 1. protocol.py
**Ubicación:** `Working/LAST_DINNER/Sources/protocol.py`
**Tamaño:** 6.9KB
**Función:** Implementación core del protocolo
**Métodos principales:**
- Inicialización de sesiones
- Validación de mensajes
- Codificación/decodificación de protocolo
- Gestión de estados

#### 2. last_dinner_endpoints.py
**Ubicación:** `Working/LAST_DINNER/Sources/last_dinner_endpoints.py`
**Tamaño:** 1.3KB
**Función:** Endpoints API para integración
**Endpoints:**
- `/last_dinner/init` - Inicialización
- `/last_dinner/validate` - Validación
- `/last_dinner/close` - Cierre de sesión

#### 3. Tests
**Ubicación:** `Working/LAST_DINNER/Sources/test_*.py`
**Cantidad:** 5 archivos de test
**Cobertura:**
- test_protocol.py - Tests unitarios del protocolo
- test_endpoints.py - Tests de endpoints
- test_integration.py - Tests de integración
- test_cookie_dog_integration.py - Tests con COOKIE_DOG
- test_batch.py - Tests de procesamiento batch

### Integración con DIRIME
LAST_DINNER es utilizado por DIRIME (OS de LACHO) para:
- Comunicación entre módulos IMV
- Transferencia de datos entre agentes
- Sincronización de estado

### Integración con ELPULSAR_app
El protocolo permite:
- Frontend ELPULSAR_app ↔ Backend DIRIME/IMV
- Streaming de resultados
- Validación de sesiones de usuario

### Seguridad
- Integración con COOKIE_DOG para validación de sesiones
- Tokens de verificación por mensaje
- Validación de origen/destino

### Uso
```python
from last_dinner.protocol import LastDinnerProtocol

protocol = LastDinnerProtocol()
session = protocol.init_session()
protocol.validate_message(message)
protocol.close_session(session)
```

---
Fecha: 2026-04-05
Versión: 1.0
Estado: Documentación técnica completa
