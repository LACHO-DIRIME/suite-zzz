"""
Test integración final BLOQUE B
LAST_DINNER + Protocol + Theater
"""
from last_dinner import LastDinner, LDProtocol, LDTheaterRunner, LSDNR_ALIAS, LSDNR_VERSION

print("=== BLOQUE B INTEGRACIÓN FINAL ===")

# 1. Componentes básicos
ld = LastDinner()
protocol = LDProtocol()  # autónomo
runner = LDTheaterRunner(ld)

print(f"Component: {LSDNR_ALIAS} v{LSDNR_VERSION}")
print(f"Protocol mode: {protocol.status()['mode']}")
print(f"Theater ready: {runner._ld is not None}")

# 2. Sesión completa con theater
session = ld.open_session("22887190JPB")
print(f"Session opened: {session.id[:20]}...")

# 3. Ejecutar batch theater
results = runner.run_batch(session.id)
print(f"Theater batch: {len(results)} sequences")

# 4. Protocol handshake (autónomo)
handshake = protocol.handshake("tok_demo", session.id)
print(f"Handshake: {handshake['accepted']} ({handshake['mode']})")

# 5. Evento manual
ld.record_event(session.id, "INTEGRATION_TEST", {"block": "B"})

# 6. Sellar sesión
seal_hash = ld.seal(session.id)
print(f"Sealed: {session.is_sealed()} | hash: {seal_hash[:20]}...")

# 7. Reporte final
report = ld.get_report(session.id)
print(f"Events: {report['session']['events']}")
print(f"Component: {report['component']}")

# 8. Verificaciones finales
assert report['session']['sealed'] == True
assert report['session']['events'] == 6  # 5 theater + 1 manual
assert report['component'] == 'LSDNR_SOBERANO'
assert handshake['accepted'] == True

print("✅ BLOQUE B INTEGRATION FINAL OK")
print(f"📊 Status: {ld.status()}")
