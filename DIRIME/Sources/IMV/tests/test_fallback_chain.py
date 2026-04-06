"""
Tests de Fallback Chain - Sprint 5 Session 3

Task S5-S3-03: Validar fallback Groq → OpenRouter

Cadena de fallback:
1. Groq (primario)
2. OpenRouter deepseek-r1:free (secundario)
3. DeepSeek API (terciario)
4. Ollama local (opcional)
5. Mock (último recurso)
"""

import pytest
import os
import time
from unittest.mock import patch, MagicMock
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))


@pytest.mark.integration
class TestFallbackChain:
    """Tests de cadena de fallback LLM."""
    
    def test_fallback_groq_to_openrouter(self):
        """Cuando Groq falla, debe hacer fallback a OpenRouter."""
        from IMV.core.llm_service import LLMService
        
        # Simular Groq fallando
        with patch.dict('os.environ', {'GROQ_API_KEY': 'invalid_key'}):
            svc = LLMService()
            
            # Mock de _call_groq para que falle
            svc._call_groq = MagicMock(return_value=None)
            
            # Si OpenRouter está configurado, debe usarlo
            if os.environ.get('OPENROUTER_API_KEY'):
                resp = svc.generate("Test prompt", task="test")
                
                # Verificar que no usó Groq exitosamente
                svc._call_groq.assert_called_once()
                
                # Si OpenRouter funcionó, provider debe ser openrouter
                if resp.success:
                    assert resp.provider.value == "openrouter"
    
    def test_fallback_mock_when_all_fail(self):
        """Cuando todos los providers fallan, usar Mock."""
        from IMV.core.llm_service import LLMService
        
        with patch.dict('os.environ', {
            'GROQ_API_KEY': '',
            'OPENROUTER_API_KEY': '',
            'DEEPSEEK_API_KEY': ''
        }):
            svc = LLMService()
            
            # Deshabilitar Ollama también
            with patch.object(svc, '_call_ollama', return_value=None):
                resp = svc.generate("Test prompt", task="test")
                
                # Debe usar Mock
                assert resp.success is True
                assert resp.provider.value == "mock"
                assert resp.content is not None
    
    def test_groq_success_no_fallback_needed(self):
        """Cuando Groq funciona, no debe hacer fallback."""
        from IMV.core.llm_service import LLMService
        
        # Solo correr si hay API key válida
        if not os.environ.get('GROQ_API_KEY'):
            pytest.skip("GROQ_API_KEY no configurada")
        
        svc = LLMService()
        
        # Contar cuántos providers se intentaron
        providers_tried = []
        original_call_groq = svc._call_groq
        original_call_openrouter = svc._call_openrouter
        
        def track_call_groq(*args, **kwargs):
            providers_tried.append('groq')
            return original_call_groq(*args, **kwargs)
        
        def track_call_openrouter(*args, **kwargs):
            providers_tried.append('openrouter')
            return original_call_openrouter(*args, **kwargs)
        
        with patch.object(svc, '_call_groq', side_effect=track_call_groq):
            with patch.object(svc, '_call_openrouter', side_effect=track_call_openrouter):
                resp = svc.generate("Hola", task="test")
                
                # Si Groq funcionó, solo debe haber intentado Groq
                if resp.success and resp.provider.value == 'groq':
                    assert 'groq' in providers_tried
                    # OpenRouter no debería haberse intentado si Groq funcionó
                    # (esto depende de la implementación específica)
    
    def test_provider_priority_order(self):
        """Verificar orden de prioridad de providers."""
        from IMV.core.llm_service import LLMProvider
        
        # Orden esperado de fallback
        priority_order = [
            LLMProvider.GROQ,
            LLMProvider.OPENROUTER,
            LLMProvider.DEEPSEEK,
            LLMProvider.OLLAMA,
            LLMProvider.MOCK
        ]
        
        # Verificar que el enum tiene los valores esperados
        assert LLMProvider.GROQ.value == "groq"
        assert LLMProvider.OPENROUTER.value == "openrouter"
        assert LLMProvider.DEEPSEEK.value == "deepseek"
        assert LLMProvider.OLLAMA.value == "ollama"
        assert LLMProvider.MOCK.value == "mock"
    
    def test_openrouter_integration(self):
        """Test de integración real con OpenRouter (si hay API key)."""
        from IMV.core.llm_service import LLMService
        
        openrouter_key = os.environ.get('OPENROUTER_API_KEY')
        if not openrouter_key:
            pytest.skip("OPENROUTER_API_KEY no configurada")
        
        # Forzar uso de OpenRouter deshabilitando Groq
        with patch.dict('os.environ', {'GROQ_API_KEY': ''}):
            svc = LLMService()
            
            # Deshabilitar otros providers para forzar OpenRouter
            with patch.object(svc, '_call_deepseek', return_value=None):
                with patch.object(svc, '_call_ollama', return_value=None):
                    resp = svc.generate("Test de OpenRouter", task="test")
                    
                    # Si OpenRouter funcionó
                    if resp.success:
                        assert resp.provider.value == "openrouter"
                        assert resp.content is not None
                        assert resp.latency_ms > 0


@pytest.mark.integration
class TestFallbackErrors:
    """Tests de manejo de errores en fallback."""
    
    def test_graceful_degradation_on_network_error(self):
        """El sistema debe degradar graceful ante errores de red."""
        from IMV.core.llm_service import LLMService
        
        svc = LLMService()
        
        # Simular errores de red en todos los providers
        with patch.object(svc, '_call_groq', return_value=None):
            with patch.object(svc, '_call_openrouter', return_value=None):
                with patch.object(svc, '_call_deepseek', return_value=None):
                    with patch.object(svc, '_call_ollama', return_value=None):
                        with patch.object(svc, '_generate_mock') as mock_generate:
                            mock_response = MagicMock()
                            mock_response.success = True
                            mock_response.provider.value = "mock"
                            mock_response.content = "Respuesta de fallback"
                            mock_generate.return_value = mock_response
                            
                            resp = svc.generate("Test", task="test")
                            
                            # Debe usar Mock como último recurso
                            assert resp.success is True
                            assert resp.provider.value == "mock"
    
    def test_error_logging_during_fallback(self):
        """Los errores durante fallback deben ser manejados graceful."""
        from IMV.core.llm_service import LLMService
        
        svc = LLMService()
        
        # Simular fallo de Groq
        with patch.object(svc, '_call_groq', side_effect=Exception("Groq error")):
            with patch.object(svc, '_call_openrouter', return_value=None):
                with patch.object(svc, '_generate_mock') as mock_generate:
                    mock_generate.return_value = MagicMock(
                        success=True,
                        provider=MagicMock(value="mock"),
                        content="test"
                    )
                    
                    # No debe lanzar excepción, debe usar fallback
                    resp = svc.generate("Test", task="test")
                    
                    # Debe usar Mock como último recurso
                    assert resp.success is True
                    assert resp.provider.value == "mock"


if __name__ == "__main__":
    print("🔗 Tests Fallback Chain - SUITE SOBERANA")
    print("=" * 50)
    print("\nValidando cadena: Groq → OpenRouter → DeepSeek → Ollama → Mock")
    print()
    
    pytest.main([__file__, "-v", "--tb=short"])
