"""
Tests E2E con Groq API real - Sprint 5 Session 3

Task S5-S3-02: Tests E2E con Groq real
USAR CON MODERACIÓN - Respeta rate limits (0.5s entre calls)

Requiere: GROQ_API_KEY en environment
"""

import pytest
import os
import time
from pathlib import Path

# Skip todos si no hay API key
pytestmark = pytest.mark.skipif(
    not os.environ.get("GROQ_API_KEY"),
    reason="GROQ_API_KEY no configurada"
)


@pytest.mark.integration
class TestGroqE2E:
    """Tests End-to-End con Groq API real."""
    
    def test_security_agent_real_groq(self):
        """SecurityAgent usa Groq para analizar contexto real."""
        from IMV.core.agents.security_agent import SecurityAgent
        
        agent = SecurityAgent()
        result = agent.run_cycle()
        
        # Verificar estructura del resultado
        assert "success" in result
        assert "analysis" in result
        assert "action" in result
        
        # Si fue exitoso, verificar threat_score (numérico)
        if result.get("success"):
            analysis = result.get("analysis", {})
            if "threat_score" in analysis:
                assert isinstance(analysis["threat_score"], (int, float))
                assert 0 <= analysis["threat_score"] <= 10
    
    def test_optimization_agent_real_groq(self):
        """OptimizationAgent usa Groq para recomendaciones."""
        from IMV.core.agents.optimization_agent import OptimizationAgent
        
        agent = OptimizationAgent()
        result = agent.run_cycle()
        
        # Verificar estructura
        assert "success" in result
        analysis = result.get("analysis", {})
        # El agente devuelve has_issues, priority, issues_detected, recommendations, summary
        assert any(key in analysis for key in ["has_issues", "priority", "issues_detected", "summary"]) or "error" in result
        
        # Verificar que el ciclo completó
        assert result.get("cycle", 0) > 0
    
    def test_llm_service_groq_response_format(self):
        """LLMService genera respuestas con formato correcto vía Groq."""
        from IMV.core.llm_service import LLMService
        
        svc = LLMService()
        resp = svc.generate("Responde solo el número 42.", task="test")
        
        # Verificar respuesta
        assert resp.success is True
        assert resp.provider.value == "groq"
        assert "42" in resp.content or "cuarenta y dos" in resp.content.lower()
        assert resp.latency_ms > 0
    
    def test_groq_rate_limiter_prevents_spam(self):
        """GroqRateLimiter impide llamadas muy frecuentes."""
        from IMV.core.llm_service import GroqRateLimiter
        
        limiter = GroqRateLimiter(min_interval=0.5)
        
        # Primera llamada - inmediata
        start = time.time()
        limiter.wait()
        t1 = time.time() - start
        
        # Segunda llamada - debe esperar
        start = time.time()
        limiter.wait()
        t2 = time.time() - start
        
        # La segunda llamada debe haber esperado al menos 0.5s
        assert t2 >= 0.5, f"Rate limiter no funcionó: {t2}s"
        
        # La primera debe ser inmediata
        assert t1 < 0.1, f"Primera llamada tardó demasiado: {t1}s"
    
    def test_dashboard_insights_endpoint(self):
        """Dashboard /api/insights usa Groq para generar insights."""
        import requests
        import json
        
        # Asumimos dashboard corriendo en localhost:5000
        try:
            resp = requests.get("http://localhost:5000/api/insights", timeout=10)
            
            if resp.status_code == 200:
                data = resp.json()
                
                # Verificar estructura
                assert "insights" in data
                assert "generated_by" in data
                
                # Verificar insights
                insights = data["insights"]
                assert isinstance(insights, list)
                
                if len(insights) > 0:
                    for insight in insights:
                        assert "title" in insight
                        assert "priority" in insight
                        assert "action" in insight
        except requests.ConnectionError:
            pytest.skip("Dashboard no está corriendo en localhost:5000")


@pytest.mark.integration
class TestGroqE2ERAM:
    """Tests E2E validando uso de RAM ≤ 12GB."""
    
    def test_ram_usage_during_llm_calls(self):
        """Verificar que RAM se mantiene ≤ 12GB durante llamadas LLM."""
        import psutil
        import gc
        from IMV.core.llm_service import LLMService
        
        # Medir RAM inicial
        gc.collect()
        process = psutil.Process()
        ram_inicial = process.memory_info().rss / (1024**3)  # GB
        
        # Realizar múltiples llamadas LLM
        svc = LLMService()
        prompts = [
            "¿Qué es Python?",
            "¿Cuál es la capital de Francia?",
            "¿Qué hora es?",
        ]
        
        for prompt in prompts:
            svc.generate(prompt, task="test")
            gc.collect()
        
        # Medir RAM final
        ram_final = process.memory_info().rss / (1024**3)  # GB
        
        # Verificar límite
        assert ram_final <= 12.0, f"RAM excedió 12GB: {ram_final:.2f}GB"
        
        # Verificar que no hay fuga significativa (>500MB)
        assert (ram_final - ram_inicial) < 0.5, f"Fuga de memoria detectada: {(ram_final - ram_inicial):.2f}GB"


if __name__ == "__main__":
    print("🔬 Tests E2E Groq - SUITE SOBERANA")
    print("=" * 50)
    print("\n⚠️  ATENCIÓN: Estos tests usan la API real de Groq.")
    print("   Respetar rate limits (0.5s entre calls)")
    print("   Costo estimado: ~$0.01 por ejecución completa")
    print()
    
    if not os.environ.get("GROQ_API_KEY"):
        print("❌ GROQ_API_KEY no configurada. Tests skipeados.")
        print("   export GROQ_API_KEY='gsk_xxxxx'")
    else:
        pytest.main([__file__, "-v", "--tb=short"])
