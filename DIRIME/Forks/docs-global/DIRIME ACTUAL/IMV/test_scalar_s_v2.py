from core.scalar_s_v2 import ScalarSV2

sv2 = ScalarSV2()
r = sv2.calculate()
print("=== ScalarS v2 básico ===")
print(f"S_v2 = {r['s']}")
print(f"version: {r['version']}")
print(f"status: {r['status']}")
print(f"ok: {r['ok_count']}/{r['ok_count']+r['fail_count']} componentes")
print(f"ScalarS v2 básico OK")
