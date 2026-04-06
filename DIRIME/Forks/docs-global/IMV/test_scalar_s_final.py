from core.scalar_s_v2 import ScalarSV2

sv2 = ScalarSV2()
r = sv2.calculate()

print("=== SCALAR S v2 SPRINT 2 FINAL ===")
print(f"S_V2 = {r['s']}")
print(f"status: {r['status']}")
print(f"ok: {r['ok_count']}/{r['ok_count']+r['fail_count']} componentes")
print(f"\nDetalle:")
for name, comp in r["components"].items():
    icon = "✅" if comp["ok"] else "❌"
    err = f" → {comp['error'][:40]}" if comp["error"] else ""
    print(f"  {icon} {name:<25}{err}")
print(f"\n{'✅ SPRINT 2 OK' if r['s'] >= r['scalar_min'] else '⚠️ DEGRADED'}")
