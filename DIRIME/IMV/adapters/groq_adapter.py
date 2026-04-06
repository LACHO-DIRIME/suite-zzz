#!/usr/bin/env python3
"""
groq_adapter.py — Adapter para Groq API
Integración NLP con IMV para procesamiento de lenguaje natural
"""

import os
import requests
import json
from typing import Dict, List, Optional
from pathlib import Path

class GroqAdapter:
    """Adapter para integración con Groq API."""
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.environ.get('GROQ_API_KEY')
        self.base_url = "https://api.groq.com/openai/v1"
        self.model = "llama-3.1-8b-instant"
        
    def test_connection(self) -> Dict:
        """Testea conexión con Groq API."""
        if not self.api_key:
            return {"status": "ERROR", "message": "GROQ_API_KEY no configurada"}
        
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={
                    "model": self.model,
                    "messages": [{"role": "user", "content": "ping"}],
                    "max_tokens": 10
                },
                timeout=10
            )
            if response.status_code == 200:
                return {"status": "OK", "message": "Groq API conectada"}
            else:
                return {"status": "ERROR", "code": response.status_code}
        except Exception as e:
            return {"status": "ERROR", "message": str(e)}
    
    def process_lacho_sentence(self, sentence: str) -> Dict:
        """Procesa sentencia LACHO con NLP."""
        if not self.api_key:
            return {"error": "No API key"}
        
        prompt = f"""Analiza esta sentencia LACHO y extrae: biblioteca, sujeto, verbo, objeto, nudo, term.
        Sentencia: {sentence}
        Responde en JSON: {{"library": "...", "subject": "...", "verb": "...", "object": "...", "knot": "...", "term": "..."}}"""
        
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={
                    "model": self.model,
                    "messages": [{"role": "user", "content": prompt}],
                    "max_tokens": 200,
                    "temperature": 0.1
                },
                timeout=15
            )
            
            if response.status_code == 200:
                content = response.json()['choices'][0]['message']['content']
                try:
                    return json.loads(content)
                except:
                    return {"raw_response": content, "parsed": False}
            else:
                return {"error": f"HTTP {response.status_code}"}
        except Exception as e:
            return {"error": str(e)}
    
    def validate_with_historical_context(self, sentence: str, historical_data: List[Dict]) -> Dict:
        """Valida sentencia usando contexto histórico de cristales."""
        context = "\n".join([f"- {c.get('form', 'N/A')}: {c.get('frequency', 0)} usos" 
                            for c in historical_data[:10]])
        
        prompt = f"""Valida esta sentencia LACHO contra cristales históricos.
        
        Sentencia: {sentence}
        
        Cristales históricos:
        {context}
        
        ¿Es válida según el contexto histórico? Responde: VALID, INVALID, o WARNING"""
        
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={
                    "model": self.model,
                    "messages": [{"role": "user", "content": prompt}],
                    "max_tokens": 50
                },
                timeout=15
            )
            
            if response.status_code == 200:
                result = response.json()['choices'][0]['message']['content'].strip()
                return {"validation": result, "source": "groq_nlp"}
            return {"validation": "UNKNOWN", "error": "API error"}
        except Exception as e:
            return {"validation": "ERROR", "error": str(e)}

# Instancia global
_groq_adapter = None

def get_adapter() -> GroqAdapter:
    """Obtiene instancia singleton del adapter."""
    global _groq_adapter
    if _groq_adapter is None:
        _groq_adapter = GroqAdapter()
    return _groq_adapter

def test_groq_connection() -> Dict:
    """Testea conexión Groq desde IMV."""
    return get_adapter().test_connection()

def nlp_process_sentence(sentence: str) -> Dict:
    """Procesa sentencia con NLP."""
    return get_adapter().process_lacho_sentence(sentence)

def nlp_validate_historical(sentence: str, crystals: List[Dict]) -> Dict:
    """Valida usando contexto histórico."""
    return get_adapter().validate_with_historical_context(sentence, crystals)

if __name__ == "__main__":
    print("🧪 Testing Groq Adapter...")
    adapter = GroqAdapter()
    result = adapter.test_connection()
    print(f"Status: {result}")
