# Test Grammar import
try:
    from core.grammar import Grammar
    g = Grammar()
    result = g.validate("TRUST FOUNDATION =><= .. ok .. x --[As de Guía] [term]")
    print(f"Grammar OK: {result}")
except Exception as e:
    print(f"Grammar ERROR: {e}")

# Test cookie_dog import
try:
    from cookie_dog.core import CookieDog
    cd = CookieDog()
    print("CookieDog OK")
except Exception as e:
    print(f"CookieDog ERROR: {e}")

# Test LSP import
try:
    import sys
    sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[3]))
    from TOOLS.lsp.hover import HoverProvider
    h = HoverProvider()
    print("LSP OK")
except Exception as e:
    print(f"LSP ERROR: {e}")

# Test scalar_s_v1
try:
    from core.scalar_s import ScalarS
    r = ScalarS().calculate()
    print(f"ScalarS v1 OK: s={r['s']}")
except Exception as e:
    print(f"ScalarS v1 ERROR: {e}")
