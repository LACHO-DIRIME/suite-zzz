"""
Test Tarea 11 - LDProtocol + CookieDog integration
Verificación final si el problema fue solucionado
"""
import sys, os

# Agregar paths necesarios
BASE = os.environ.get("BASE", "/media/Personal/ESPACIO_LACHO_RAM_12GB/suite01-04-26-10-05")
IMV = os.path.join(BASE, "TRABAJO_COMPRIMIDO_INTERNO/DIRIME ACTUAL/IMV")
LAST_DINNER = os.path.join(BASE, "TRABAJO_COMPRIMIDO_INTERNO/LAST_DINNER")

sys.path.insert(0, IMV)
sys.path.insert(0, LAST_DINNER)

print("=== TEST TAREA 11 - COOKIE_DOG INTEGRATION ===")

try:
    # Test 1: Import LDProtocol
    from last_dinner.protocol import LDProtocol
    print("✅ LDProtocol import OK")
    
    # Test 2: Import CookieDog
    from api.cookie_dog.core import CookieDog
    print("✅ CookieDog import OK")
    
    # Test 3: Crear instancias
    p = LDProtocol()
    cd = CookieDog()
    print("✅ Instancias creadas OK")
    
    # Test 4: Handshake LDProtocol (autónomo)
    result = p.handshake("tok_test", "ld_test")
    print(f"✅ Handshake autónomo: {result}")
    
    # Test 5: Integración real (si funciona)
    try:
        # Intentar handshake con CookieDog real
        session = cd.create_session("22887190JPB")
        token = session.add_token(ttl=3600)
        
        result = p.handshake(token.token_id, "ld_integration")
        print(f"✅ Handshake integrado: {result}")
        
        # Test 6: Revocación
        revoke_result = p.revoke_on_seal(token.token_id, "ld_integration")
        print(f"✅ Revocación: {revoke_result}")
        
        print("\n🎉 TAREA 11 COMPLETADA - CookieDog integration funciona!")
        
    except Exception as e:
        print(f"⚠️ Error en integración: {e}")
        print("❌ TAREA 11 aún falla - CookieDog integration no resuelta")
        
except Exception as e:
    print(f"❌ Error crítico: {e}")
    print("❌ TAREA 11 no solucionada")
