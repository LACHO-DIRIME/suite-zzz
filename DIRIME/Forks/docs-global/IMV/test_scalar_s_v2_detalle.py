from core.scalar_s_v2 import ScalarSV2

sv2 = ScalarSV2()
r = sv2.calculate()
print("=== DETALLE COMPONENTES SCALAR S v2 ===")
print(f"S_v2 = {r['s']}")
print(f"status: {r['status']} (min: {r['scalar_min']})")
print(f"ok: {r['ok_count']}/{r['ok_count']+r['fail_count']} componentes")
print(f"\nDetalle por componente:")
for name, comp in r["components"].items():
    icon = "✅" if comp["ok"] else "❌"
    err = f" → {comp['error'][:40]}" if comp["error"] else ""
    print(f"  {icon} {name:<25} score={comp['score']:.1f} {err}")
print(f"\n{'✅ SPRINT 2 OK' if r['s'] >= r['scalar_min'] else '⚠️ DEGRADED'}")
