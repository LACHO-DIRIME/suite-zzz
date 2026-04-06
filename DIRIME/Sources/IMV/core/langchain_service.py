"""
LangChain Integration for elpulsar.app
SPRINT 6/7 — Free Resources Only
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass
import os

# LangChain imports (free tier)
try:
    from langchain_community.llms import HuggingFaceHub, OpenAI
    from langchain_community.chat_models import ChatGroq
    from langchain.prompts import PromptTemplate
    from langchain.chains import LLMChain, SimpleSequentialChain
    LANGCHAIN_AVAILABLE = True
except ImportError:
    LANGCHAIN_AVAILABLE = False
    print("[WARN] LangChain not installed. Run: pip install langchain langchain-community")


@dataclass
class ChainResult:
    output: str
    model: str
    tokens_used: int = 0


class LangChainService:
    """
    Servicio LangChain usando solo recursos gratuitos:
    - ChatGroq (free tier: 14,400 req/day)
    - HuggingFaceHub (free: 1000 req/day)
    """
    
    def __init__(self):
        self.groq_key = os.environ.get("GROQ_API_KEY")
        self.hf_key = os.environ.get("HF_API_KEY")
        self._chains: Dict[str, Any] = {}
        
    def get_groq_chat(self, model: str = "llama-3.1-8b-instant"):
        """ChatGroq con modelo gratuito"""
        if not LANGCHAIN_AVAILABLE or not self.groq_key:
            return None
        
        from langchain_community.chat_models import ChatGroq
        return ChatGroq(
            groq_api_key=self.groq_key,
            model_name=model,
            temperature=0.3,
            max_tokens=1024,
        )
    
    def get_hf_llm(self, model: str = "HuggingFaceH4/zephyr-7b-beta"):
        """HuggingFaceHub gratuito"""
        if not LANGCHAIN_AVAILABLE or not self.hf_key:
            return None
            
        from langchain_community.llms import HuggingFaceHub
        return HuggingFaceHub(
            huggingfacehub_api_token=self.hf_key,
            repo_id=model,
            model_kwargs={"temperature": 0.3, "max_new_tokens": 512}
        )
    
    def create_summary_chain(self) -> Optional[Any]:
        """Chain para resumir textos"""
        llm = self.get_groq_chat("llama-3.1-8b-instant")
        if not llm:
            return None
            
        template = """Resume el siguiente texto en {max_words} palabras máximo:

Texto: {text}

Resumen:"""
        
        prompt = PromptTemplate(
            input_variables=["text", "max_words"],
            template=template
        )
        
        return LLMChain(llm=llm, prompt=prompt)
    
    def create_code_analysis_chain(self) -> Optional[Any]:
        """Chain para analizar código"""
        llm = self.get_groq_chat("llama-3.3-70b-versatile")
        if not llm:
            return None
            
        template = """Analiza este código {language}:

```{language}
{code}
```

Proporciona:
1. Qué hace el código
2. Posibles bugs o mejoras
3. Complejidad estimada

Análisis:"""
        
        prompt = PromptTemplate(
            input_variables=["code", "language"],
            template=template
        )
        
        return LLMChain(llm=llm, prompt=prompt)
    
    def create_agent_teach_chain(self) -> Optional[Any]:
        """Chain para que agentes enseñen (LAST_DINNER)"""
        llm = self.get_groq_chat("llama-3.1-8b-instant")
        if not llm:
            return None
            
        template = """Eres un agente {agent_type} del sistema elpulsar.app.
Tu conocimiento actual: {knowledge}

Enseña a otros agentes sobre tu dominio de manera estructurada:
1. Conceptos clave
2. Datos importantes
3. Mejores prácticas

Enseñanza:"""
        
        prompt = PromptTemplate(
            input_variables=["agent_type", "knowledge"],
            template=template
        )
        
        return LLMChain(llm=llm, prompt=prompt)
    
    def run_summary(self, text: str, max_words: int = 100) -> ChainResult:
        """Ejecuta chain de resumen"""
        chain = self.create_summary_chain()
        if not chain:
            return ChainResult(
                output=f"[Stub resumen de {len(text)} chars]",
                model="stub",
                tokens_used=0
            )
        
        try:
            result = chain.run(text=text, max_words=max_words)
            return ChainResult(
                output=result,
                model="llama-3.1-8b-instant",
                tokens_used=len(text.split()) + len(result.split())
            )
        except Exception as e:
            return ChainResult(
                output=f"Error: {str(e)}",
                model="error",
                tokens_used=0
            )
    
    def run_code_analysis(self, code: str, language: str = "python") -> ChainResult:
        """Ejecuta chain de análisis de código"""
        chain = self.create_code_analysis_chain()
        if not chain:
            return ChainResult(
                output=f"[Stub análisis de {language} code]",
                model="stub",
                tokens_used=0
            )
        
        try:
            result = chain.run(code=code[:2000], language=language)  # Limitar tokens
            return ChainResult(
                output=result,
                model="llama-3.3-70b-versatile",
                tokens_used=len(code.split()) + len(result.split())
            )
        except Exception as e:
            return ChainResult(
                output=f"Error: {str(e)}",
                model="error",
                tokens_used=0
            )
    
    def get_available_providers(self) -> Dict[str, bool]:
        """Lista providers disponibles"""
        return {
            "langchain_installed": LANGCHAIN_AVAILABLE,
            "groq": bool(self.groq_key),
            "huggingface": bool(self.hf_key),
        }


# Instancia global
_langchain_service: Optional[LangChainService] = None


def get_langchain_service() -> LangChainService:
    """Singleton"""
    global _langchain_service
    if _langchain_service is None:
        _langchain_service = LangChainService()
    return _langchain_service


if __name__ == "__main__":
    # Test
    service = get_langchain_service()
    print("Providers disponibles:", service.get_available_providers())
    
    if service.get_available_providers()["groq"]:
        result = service.run_summary("elpulsar.app es un sistema soberano de gestión de agentes.", max_words=20)
        print(f"Summary: {result.output[:100]}...")
