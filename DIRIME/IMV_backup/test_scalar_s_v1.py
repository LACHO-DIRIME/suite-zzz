# Debug scalar_s_v1
try:
    from core.scalar_s import ScalarS
    r = ScalarS().calculate()
    print(f"ScalarS v1 OK: s={r['s']}")
    print(f"Componentes: {r}")
except Exception as e:
    print(f"ScalarS v1 ERROR: {e}")
    import traceback
    traceback.print_exc()
