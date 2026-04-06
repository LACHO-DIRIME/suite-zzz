"""
MÉTRICAS FINALES SPRINT 2
"""
from core.scalar_s import ScalarS
from core.scalar_s_v2 import ScalarSV2
import time

print("=== MÉTRICAS FINALES SPRINT 2 ===")

# Scalar S v1 (ledger-based)
start = time.time()
s1 = ScalarS().calculate()
t1 = (time.time() - start) * 1000

# Scalar S v2 (component-based)
start = time.time()
s2 = ScalarSV2().calculate()
t2 = (time.time() - start) * 1000

print(f"\n📊 SCALAR S COMPARATIVO:")
print(f"  v1 (ledger):    {s1['s']:.3f} ({s1['status']}) - {t1:.1f}ms")
print(f"  v2 (component): {s2['s']:.3f} ({s2['status']}) - {t2:.1f}ms")
print(f"  mejora:        +{(s2['s'] - s1['s']):.3f} puntos ({((s2['s']/max(s1['s'],0.001)-1)*100):+.1f}%)")

print(f"\n🧪 COMPONENTES V2:")
for name, comp in s2["components"].items():
    icon = "✅" if comp["ok"] else "❌"
    print(f"  {icon} {name:<20} score={comp['score']:.1f} {comp['elapsed_ms']:.1f}ms")

print(f"\n📈 RESUMEN SPRINT 2:")
print(f"  Componentes OK:   {s2['ok_count']}/{s2['ok_count']+s2['fail_count']}")
print(f"  Umbral mínimo:    {s2['scalar_min']}")
print(f"  Estado final:     {s2['status']}")
print(f"  Versión:          {s2['version']}")

# Validación final
assert s2['s'] >= s2['scalar_min'], f"S_v2 debe superar umbral mínimo"
assert s2['status'] == 'OK', f"Status debe ser OK"

print(f"\n✅ SPRINT 2 COMPLETADO CON ÉXITO")
