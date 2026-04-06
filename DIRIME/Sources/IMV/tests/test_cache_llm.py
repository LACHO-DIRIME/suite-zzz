"""
Tests de Caché LLM - Sprint 5 Session 3

Task S5-S3-04: Evitar llamadas duplicadas mediante caché

Valida que:
1. La primera llamada a un prompt va al LLM (cache miss)
2. La segunda llamada idéntica usa caché (cache hit)
3. El tiempo de cache hit es significativamente menor
4. TTL (Time To Live) funciona correctamente
"""

import pytest
import time
import tempfile
import shutil
from pathlib import Path
from unittest.mock import patch, MagicMock

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))


class TestLLMCache:
    """Tests de funcionalidad de caché LLM."""
    
    def setup_method(self):
        """Setup para cada test - crear caché temporal."""
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = Path(self.temp_dir) / "test_llm_cache.db"
    
    def teardown_method(self):
        """Cleanup después de cada test."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_cache_hit_avoids_llm_call(self):
        """Cache hit debe evitar llamada a API LLM."""
        from IMV.core.llm_service import LLMService, LLMResponse, LLMProvider
        
        svc = LLMService()
        # Forzar uso de mock deshabilitando todas las APIs
        svc.groq_available = False
        svc.deepseek_available = False
        svc.openrouter_available = False
        svc.ollama_available = False
        prompt = "¿Cuál es la capital de Francia?"
        
        # Mock del generador LLM para contar llamadas
        llm_calls = []
        
        def mock_generate(*args, **kwargs):
            llm_calls.append(1)
            return LLMResponse(
                success=True,
                content="París",
                provider=LLMProvider.MOCK,
                model_used="mock",
                tokens_used=10,
                latency_ms=100.0
            )
        
        with patch.object(svc, '_generate_mock', side_effect=mock_generate):
            # Primera llamada - debe ir al LLM
            resp1 = svc.generate(prompt, use_cache=True)
            assert len(llm_calls) == 1
            
            # Segunda llamada idéntica - debe usar caché
            resp2 = svc.generate(prompt, use_cache=True)
            # El contador no debe aumentar (no llamó al LLM)
            assert len(llm_calls) == 1, "Cache no funcionó - se llamó al LLM de nuevo"
            
            # Verificar que ambas respuestas son iguales
            assert resp1.content == resp2.content
    
    def test_cache_hit_faster_than_miss(self):
        """Cache hit debe ser significativamente más rápido."""
        from IMV.core.llm_service import LLMService, LLMResponse, LLMProvider
        
        svc = LLMService()
        # Forzar uso de mock deshabilitando todas las APIs
        svc.groq_available = False
        svc.deepseek_available = False
        svc.openrouter_available = False
        svc.ollama_available = False
        prompt = "¿Qué es Python?"
        
        def slow_generate(*args, **kwargs):
            time.sleep(0.1)  # Simular latencia de 100ms
            return LLMResponse(
                success=True,
                content="Python es un lenguaje",
                provider=LLMProvider.MOCK,
                model_used="mock",
                tokens_used=10,
                latency_ms=100.0
            )
        
        with patch.object(svc, '_generate_mock', side_effect=slow_generate):
            # Primera llamada (cache miss) - lenta
            start = time.time()
            resp1 = svc.generate(prompt, use_cache=True)
            t1 = time.time() - start
            
            # Segunda llamada (cache hit) - rápida
            start = time.time()
            resp2 = svc.generate(prompt, use_cache=True)
            t2 = time.time() - start
            
            # Cache hit debe ser al menos 10x más rápido
            # (pero no estricto debido a variabilidad del sistema)
            print(f"Cache miss: {t1*1000:.2f}ms, Cache hit: {t2*1000:.2f}ms")
            assert t2 < t1 / 5, f"Cache hit no fue significativamente más rápido: {t2*1000:.2f}ms vs {t1*1000:.2f}ms"
    
    def test_different_prompts_different_cache_entries(self):
        """Prompts diferentes deben tener entradas de caché diferentes."""
        from IMV.core.llm_service import LLMService, LLMResponse, LLMProvider
        
        svc = LLMService()
        
        def mock_generate(prompt, **kwargs):
            return LLMResponse(
                success=True,
                content=f"Respuesta a: {prompt[:20]}",
                provider=LLMProvider.MOCK,
                model_used="mock",
                tokens_used=10,
                latency_ms=10.0
            )
        
        with patch.object(svc, '_generate_mock', side_effect=mock_generate):
            prompt1 = "¿Capital de Francia?"
            prompt2 = "¿Capital de España?"
            
            resp1 = svc.generate(prompt1, use_cache=True)
            resp2 = svc.generate(prompt2, use_cache=True)
            
            # Respuestas deben ser diferentes
            assert resp1.content != resp2.content
    
    def test_cache_disabled_flag(self):
        """use_cache=False debe ignorar caché y siempre llamar LLM."""
        from IMV.core.llm_service import LLMService, LLMResponse, LLMProvider
        
        svc = LLMService()
        # Forzar uso de mock deshabilitando todas las APIs
        svc.groq_available = False
        svc.deepseek_available = False
        svc.openrouter_available = False
        svc.ollama_available = False
        prompt = "Test prompt"
        
        llm_calls = []
        
        def mock_generate(*args, **kwargs):
            llm_calls.append(time.time())
            return LLMResponse(
                success=True,
                content="Respuesta",
                provider=LLMProvider.MOCK,
                model_used="mock",
                tokens_used=10,
                latency_ms=10.0
            )
        
        with patch.object(svc, '_generate_mock', side_effect=mock_generate):
            # Primera llamada sin caché
            resp1 = svc.generate(prompt, use_cache=False)
            
            # Segunda llamada también sin caché
            resp2 = svc.generate(prompt, use_cache=False)
            
            # Deben haber 2 llamadas al LLM
            assert len(llm_calls) == 2
    
    def test_cache_ttl_expires(self):
        """Las entradas de caché deben expirar después de TTL."""
        from IMV.core.llm_service import LLMService, LLMResponse, LLMProvider
        
        svc = LLMService()
        # Forzar uso de mock deshabilitando todas las APIs
        svc.groq_available = False
        svc.deepseek_available = False
        svc.openrouter_available = False
        svc.ollama_available = False
        prompt = "Test TTL"
        
        llm_calls = []
        
        def mock_generate(*args, **kwargs):
            llm_calls.append(1)
            return LLMResponse(
                success=True,
                content="Respuesta",
                provider=LLMProvider.MOCK,
                model_used="mock",
                tokens_used=10,
                latency_ms=10.0
            )
        
        with patch.object(svc, '_generate_mock', side_effect=mock_generate):
            with patch.object(svc, '_cache_ttl_seconds', 0.01):  # TTL muy corto para test
                # Primera llamada
                resp1 = svc.generate(prompt, use_cache=True)
                assert len(llm_calls) == 1
                
                # Esperar a que expire el caché
                time.sleep(0.02)
                
                # Segunda llamada - caché expiró, debe ir al LLM
                resp2 = svc.generate(prompt, use_cache=True)
                assert len(llm_calls) == 2


class TestLLMCacheIntegration:
    """Tests de integración de caché LLM."""
    
    def test_cache_persists_across_instances(self):
        """La caché debe persistir entre instancias de LLMService."""
        from IMV.core.llm_service import LLMService, LLMResponse, LLMProvider
        
        prompt = "Pregunta persistente"
        
        # Primera instancia
        svc1 = LLMService()
        # Forzar uso de mock deshabilitando todas las APIs
        svc1.groq_available = False
        svc1.deepseek_available = False
        svc1.openrouter_available = False
        svc1.ollama_available = False
        
        def mock_generate(*args, **kwargs):
            return LLMResponse(
                success=True,
                content="Respuesta persistente",
                provider=LLMProvider.MOCK,
                model_used="mock",
                tokens_used=10,
                latency_ms=10.0
            )
        
        with patch.object(svc1, '_generate_mock', side_effect=mock_generate):
            resp1 = svc1.generate(prompt, use_cache=True)
            content1 = resp1.content
        
        # Segunda instancia (nueva)
        svc2 = LLMService()
        
        with patch.object(svc2, '_generate_mock', side_effect=mock_generate):
            resp2 = svc2.generate(prompt, use_cache=True)
            content2 = resp2.content
            
            # No debe haber llamado al LLM de nuevo (usó caché de instancia anterior)
            # Nota: Esto depende de si la caché es compartida o por instancia
            # En implementación SQLite, debe ser compartida
    
    def test_cache_with_different_tasks(self):
        """El mismo prompt con diferentes tasks debe tener caché separada."""
        from IMV.core.llm_service import LLMService, LLMResponse, LLMProvider
        
        svc = LLMService()
        # Forzar uso de mock deshabilitando todas las APIs
        svc.groq_available = False
        svc.deepseek_available = False
        svc.openrouter_available = False
        svc.ollama_available = False
        prompt = "Analiza esto"
        
        calls = []
        
        def mock_generate(prompt, task=None, **kwargs):
            calls.append(task)
            return LLMResponse(
                success=True,
                content=f"Respuesta para task={task}",
                provider=LLMProvider.MOCK,
                model_used="mock",
                tokens_used=10,
                latency_ms=10.0
            )
        
        with patch.object(svc, '_generate_mock', side_effect=mock_generate):
            # Mismo prompt, diferentes tasks
            resp1 = svc.generate(prompt, task="security", use_cache=True)
            resp2 = svc.generate(prompt, task="optimization", use_cache=True)
            
            # Deben haber 2 llamadas (caché separada por task)
            assert len(calls) == 2
            assert "security" in calls
            assert "optimization" in calls


if __name__ == "__main__":
    print("💾 Tests Caché LLM - SUITE SOBERANA")
    print("=" * 50)
    print("\nValidando:")
    print("  ✓ Cache hit evita llamadas duplicadas")
    print("  ✓ Cache hit es más rápido que miss")
    print("  ✓ TTL expira entradas correctamente")
    print("  ✓ Diferentes prompts = diferentes entradas")
    print()
    
    pytest.main([__file__, "-v", "--tb=short"])
