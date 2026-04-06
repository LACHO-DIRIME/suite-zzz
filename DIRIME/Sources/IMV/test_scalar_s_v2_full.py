from core.scalar_s_v2 import ScalarSV2
import time

sv2 = ScalarSV2()
start = time.time()
r = sv2.calculate()
elapsed = (time.time() - start) * 1000

print("=== SCALAR S v2 COMPLETO ===")
print(f"S_v2 = {r['s']}")
print(f"version: {r['version']}")
print(f"status: {r['status']}")
print(f"scalar_min: {r['scalar_min']}")
print(f"ok: {r['ok_count']}/{r['ok_count']+r['fail_count']} componentes")
print(f"elapsed: {elapsed:.1f}ms")

# Validaciones
assert r['s'] >= 0.8, f"S_v2 debe ser >=0.8, got {r['s']}"
assert r['status'] == 'OK', f"Status debe ser OK, got {r['status']}"
assert r['ok_count'] == 9, f"Todos los componentes deben estar OK, got {r['ok_count']}"

print("\n✅ SCALAR S v2 FULL TEST OK")
