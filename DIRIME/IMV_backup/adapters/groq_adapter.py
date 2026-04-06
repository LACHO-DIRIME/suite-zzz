"""
groq_adapter.py — Adapter para agentes usando Groq API
SPRINT 6/7 — Recursos gratuitos
"""

import os
from typing import Dict, Any, Optional
from dataclasses import dataclass

# Importar llm_service si existe
try:
    from IMV.core.llm_service import get_llm_service, LLMResponse
except ImportError:
    # Stub para testing
    @dataclass
    class LLMResponse:
        content: str
        provider: str = "stub"

    def get_llm_service():
        return None


class GroqAdapter:
    """
    Adapter para que agentes usen Groq API
    Modelo por defecto: llama-3.1-8b-instant (rápido, gratuito)
    """
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.environ.get("GROQ_API_KEY")
        self.model = "llama-3.1-8b-instant"  # Default Sprint 5
        self.service = get_llm_service()
    
    def chat(self, message: str, context: Optional[str] = None) -> str:
        """
        Chat simple con contexto opcional
        """
        if context:
            prompt = f"Contexto:\n{context}\n\nPregunta: {message}"
        else:
            prompt = message
        
        if self.service:
            response = self.service.generate(prompt, task="fast")
            return response.content
        else:
            # Fallback simple
            return f"[Stub response para: {message[:50]}...]"
    
    def analyze_code(self, code: str, language: str = "python") -> Dict[str, Any]:
        """
        Analiza código usando Groq
        """
        prompt = f"""
Analiza este código {language} y proporciona:
1. Resumen de qué hace
2. Posibles bugs o mejoras
3. Complejidad estimada

Código:
```{language}
{code}
```

Responde en JSON con keys: summary, issues, complexity
"""
        if self.service:
            response = self.service.generate(prompt, task="code")
            return {"analysis": response.content, "provider": response.provider}
        else:
            return {"analysis": "Stub analysis", "provider": "stub"}
    
    def generate_docstring(self, code: str, language: str = "python") -> str:
        """
        Genera docstring para código
        """
        prompt = f"""
Genera un docstring profesional para este código {language}:

```{language}
{code}
```

Solo el docstring, sin explicaciones adicionales.
"""
        if self.service:
            response = self.service.generate(prompt, task="code")
            return response.content
        else:
            return f'"""Stub docstring for {language} code."""'
    
    def summarize_text(self, text: str, max_words: int = 100) -> str:
        """
        Resume texto largo
        Sprint 5: Streaming para archivos grandes (LOW_RAM R3)
        """
        # Para textos muy largos, procesar en chunks
        if len(text) > 4000:
            text = text[:4000] + "... [texto truncado para rate limit]"
        
        prompt = f"Resume el siguiente texto en máximo {max_words} palabras:\n\n{text}"
        
        if self.service:
            response = self.service.generate(prompt, task="fast")
            return response.content
        else:
            return f"[Resumen stub de {len(text)} chars]"


# Instancia global
def get_groq_adapter() -> GroqAdapter:
    return GroqAdapter()

