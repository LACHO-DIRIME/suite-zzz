# LAST_DINNER

## ¿Qué es?
LAST_DINNER es el protocolo soberano de cierre de sesión activa.
Es el contrapunto del theater: donde el theater abre y ejecuta,
LAST_DINNER registra, sella y archiva el estado final de una sesión.

## Componentes Sprint 2
- `last_dinner/core.py`     — Motor central: registro + sellado
- `last_dinner/protocol.py` — Protocolo de handshake con COOKIE_DOG
- `last_dinner/theater.py`  — Integración dry-run con theater LACHO

## Alias
- Sistema: LSDNR_SOBERANO
- Versión: 0.1.0-sprint2

## Regla fundamental
```
LAST_DINNER no destruye — SELLA y ARCHIVA.
Todo lo que entra sale con timestamp soberano.
```

## Uso básico
```python
from last_dinner.core import LastDinner
ld = LastDinner()
session = ld.open_session("22887190JPB")
ld.record_event(session.id, "TRUST_GATE_EXECUTED", {"score": 0.88})
ld.seal(session.id)
report = ld.get_report(session.id)
```
