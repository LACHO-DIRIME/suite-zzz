from last_dinner.core import LastDinner
from last_dinner.theater import LDTheaterRunner

ld = LastDinner()
session = ld.open_session("22887190JPB")
runner = LDTheaterRunner(ld)

# Ejecutar batch
runner.run_batch(session.id)

# Registrar evento extra
ld.record_event(session.id, "SCALAR_S_CHECK", {"s": 0.85, "ok": True})

# Sellar
seal_hash = ld.seal(session.id)
print("sealed:", session.is_sealed())
print("seal_hash:", seal_hash[:20] if seal_hash else None)

# Reporte
report = ld.get_report(session.id)
print("events en reporte:", report["session"]["events"])
print("component:", report["component"])
assert report["session"]["sealed"] == True
assert report["session"]["events"] == 6  # 5 batch + 1 manual
print("sesión completa + theater + seal OK")
