"""
llm_service.py — Sprint 6/7 Implementation
Groq API + OpenRouter + HuggingFace (all free tiers)
Following Sprint 5 LLM_APIS_REFERENCE.md guidelines
LOW_RAM optimized — no local models
"""

import os
import time
import requests
import gc
from typing import Optional, Dict, Any
from dataclasses import dataclass


@dataclass
class LLMResponse:
    content: str
    provider: str
    tokens_used: int = 0


class GroqRateLimiter:
    """
    Sprint 5: Rate limiting seguro (LOW_RAM)
    Evitar rate limit: máx 6000 tok/min → 1 request cada ~0.5s
    """
    _last_call: float = 0
    MIN_INTERVAL = 0.5  # segundos entre llamadas
    
    def wait_if_needed(self):
        elapsed = time.time() - self._last_call
        if elapsed < self.MIN_INTERVAL:
            time.sleep(self.MIN_INTERVAL - elapsed)
        self._last_call = time.time()


class LLMService:
    """
    Servicio LLM con fallback chain:
    Groq → OpenRouter → HuggingFace
    """
    
    PROVIDER_CHAIN = ["groq", "openrouter", "huggingface"]
    
    # Sprint 5: Modelos Groq gratuitos
    GROQ_MODELS = {
        "fast": "llama-3.1-8b-instant",
        "quality": "llama-3.3-70b-versatile",
        "long_context": "mixtral-8x7b-32768",
        "code": "llama-3.1-8b-instant",
    }
    
    # Sprint 5: Modelos OpenRouter gratuitos (con :free suffix)
    OPENROUTER_MODELS = {
        "reasoning": "deepseek/deepseek-r1:free",
        "code": "qwen/qwen-2.5-72b-instruct:free",
        "general": "meta-llama/llama-3.3-70b-instruct:free",
        "efficient": "microsoft/phi-4:free",
    }
    
    # Sprint 5: Modelos HuggingFace gratuitos
    HF_MODELS = {
        "chat": "HuggingFaceH4/zephyr-7b-beta",
        "code": "bigcode/starcoder2-15b",
        "general": "mistralai/Mistral-7B-Instruct-v0.3",
    }
    
    def __init__(self):
        self.rate_limiter = GroqRateLimiter()
        self._usage_log: list = []
    
    def generate(self, prompt: str, task: str = "general", max_retries: int = 3) -> LLMResponse:
        """
        Genera respuesta usando fallback chain
        Sprint 5: Groq → OpenRouter → HuggingFace
        """
        for provider in self.PROVIDER_CHAIN:
            for attempt in range(max_retries):
                try:
                    if provider == "groq":
                        result = self._groq_request(prompt, task)
                    elif provider == "openrouter":
                        result = self._openrouter_request(prompt, task)
                    elif provider == "huggingface":
                        result = self._hf_request(prompt, task)
                    else:
                        continue
                    
                    self._log_usage(provider, len(prompt.split()))
                    return result
                    
                except Exception as e:
                    if attempt == max_retries - 1:
                        self._log_error(provider, str(e))
                    time.sleep(1)  # Wait before retry
                    continue
            
            # Garbage collection entre providers (LOW_RAM R2)
            gc.collect()
        
        raise RuntimeError("Todos los providers LLM fallaron. Verificar API keys.")
    
    def _groq_request(self, prompt: str, task: str = "fast") -> LLMResponse:
        """
        Sprint 5: Groq API — Free tier 14,400 req/día, 6,000 tok/min
        """
        api_key = os.environ.get("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY no configurada")
        
        # Rate limiting (LOW_RAM protocol)
        self.rate_limiter.wait_if_needed()
        
        model = self.GROQ_MODELS.get(task, "llama-3.1-8b-instant")
        
        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 1024,
                "temperature": 0.3,
            },
            timeout=30,
        )
        response.raise_for_status()
        
        data = response.json()
        content = data["choices"][0]["message"]["content"]
        tokens = data.get("usage", {}).get("total_tokens", 0)
        
        return LLMResponse(content=content, provider="groq", tokens_used=tokens)
    
    def _openrouter_request(self, prompt: str, task: str = "reasoning") -> LLMResponse:
        """
        Sprint 5: OpenRouter — Free tier modelos con :free suffix
        """
        api_key = os.environ.get("OPENROUTER_API_KEY")
        if not api_key:
            raise ValueError("OPENROUTER_API_KEY no configurada")
        
        model = self.OPENROUTER_MODELS.get(task, "deepseek/deepseek-r1:free")
        
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "HTTP-Referer": "https://elpulsar.app",
                "X-Title": "elpulsar-app",
                "Content-Type": "application/json",
            },
            json={
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 1024,
            },
            timeout=60,  # Modelos free pueden ser lentos
        )
        response.raise_for_status()
        
        data = response.json()
        content = data["choices"][0]["message"]["content"]
        tokens = data.get("usage", {}).get("total_tokens", 0)
        
        return LLMResponse(content=content, provider="openrouter", tokens_used=tokens)
    
    def _hf_request(self, prompt: str, task: str = "chat") -> LLMResponse:
        """
        Sprint 5: HuggingFace Inference API — Free tier ~1000 req/día
        """
        api_key = os.environ.get("HF_API_KEY")
        if not api_key:
            raise ValueError("HF_API_KEY no configurada")
        
        model = self.HF_MODELS.get(task, "HuggingFaceH4/zephyr-7b-beta")
        api_url = f"https://api-inference.huggingface.co/models/{model}"
        
        response = requests.post(
            api_url,
            headers={"Authorization": f"Bearer {api_key}"},
            json={
                "inputs": prompt,
                "parameters": {"max_new_tokens": 512, "temperature": 0.3}
            },
            timeout=60,
        )
        response.raise_for_status()
        
        result = response.json()
        if isinstance(result, list):
            content = result[0].get("generated_text", "")
        else:
            content = str(result)
        
        return LLMResponse(content=content, provider="huggingface", tokens_used=0)
    
    def _log_usage(self, provider: str, prompt_tokens: int):
        """Log de uso para monitoreo"""
        self._usage_log.append({
            "provider": provider,
            "timestamp": time.time(),
            "prompt_tokens": prompt_tokens,
        })
    
    def _log_error(self, provider: str, error: str):
        """Log de errores"""
        print(f"[LLMService] Error en {provider}: {error}")
    
    def get_usage_stats(self) -> Dict[str, Any]:
        """Estadísticas de uso por provider"""
        stats = {"groq": 0, "openrouter": 0, "huggingface": 0}
        for entry in self._usage_log:
            stats[entry["provider"]] += 1
        return stats


# Instancia global
_llm_service: Optional[LLMService] = None


def get_llm_service() -> LLMService:
    """Singleton del servicio LLM"""
    global _llm_service
    if _llm_service is None:
        _llm_service = LLMService()
    return _llm_service


def quick_generate(prompt: str, task: str = "general") -> str:
    """Función helper rápida"""
    service = get_llm_service()
    response = service.generate(prompt, task)
    return response.content


# Test rápido
if __name__ == "__main__":
    print("Testing LLM Service...")
    try:
        # Test con Groq
        result = quick_generate("Hola, responde en español: ¿qué es elpulsar.app?", "fast")
        print(f"✅ Groq OK: {result[:100]}...")
    except Exception as e:
        print(f"❌ Error: {e}")
