from core.scalar_s import ScalarS
from core.scalar_s_v2 import ScalarSV2
import time

print("=== COMPARACIÓN SCALAR S v1 vs v2 ===")

# Scalar S v1
start = time.time()
s1 = ScalarS().calculate()
t1 = (time.time() - start) * 1000

# Scalar S v2
start = time.time()
s2 = ScalarSV2().calculate()
t2 = (time.time() - start) * 1000

print(f"Scalar S v1: {s1['s']:.3f} ({s1['status']}) - {t1:.1f}ms")
print(f"Scalar S v2: {s2['s']:.3f} ({s2['status']}) - {t2:.1f}ms")
print(f"Mejora: +{(s2['s'] - s1['s']):.3f} puntos")
print(f"Componentes v2: {s2['ok_count']}/{s2['ok_count']+s2['fail_count']} OK")

# Validaciones
assert s2['s'] > s1['s'], f"S_v2 debe ser mayor que S_v1"
assert s2['status'] == 'OK', f"S_v2 debe estar OK"

print("\n✅ COMPARACIÓN S_v1 vs S_v2 OK")
