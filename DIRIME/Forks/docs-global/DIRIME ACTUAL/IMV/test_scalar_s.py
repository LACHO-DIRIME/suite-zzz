from core.scalar_s import ScalarS

r = ScalarS().calculate()
print("=== ScalarS estado actual ===")
for k, v in r.items():
    print(f"  {k}: {v}")
assert "s" in r, "Debe tener key 's'"
assert 0.0 <= r["s"] <= 1.0, f"s debe estar en [0,1], got {r['s']}"
print(f"\nS = {r['s']} — OK")
