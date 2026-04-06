"""
dirime_api.py - API del Sistema Operativo DIRIME
Capa 1 - Construye sobre LACHOAPI

Esta API extiende LACHOAPI con funcionalidades del OS.
"""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass
import sys
import os

# Importar LACHOAPI base
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..', 'LACHO', 'Sources'))
from lacho_api import LACHOAPI, ValidationResult, Token


@dataclass
class IMVResult:
    """Resultado del IMV (Implementación Mínima Verificable)"""
    lacho_result: ValidationResult
    imv_valid: bool
    behavioral_score: float  # Score RAG behavioral
    ledger_recorded: bool
    audit_passed: bool
    processing_time_ms: float


@dataclass
class RAGResponse:
    """Respuesta del sistema RAG"""
    query: str
    corpus_matches: List[Dict]
    behavioral_patterns: List[str]
    suggestions: List[str]
    confidence: float


@dataclass
class LedgerEntry:
    """Entrada del ledger soberano"""
    timestamp: float
    transaction_type: str
    data: Dict[str, Any]
    hash: str
    valid: bool


class DIRIMEAPI:
    """
    API del Sistema Operativo DIRIME
    
    Construye sobre LACHOAPI para proporcionar:
    - Validación IMV completa
    - Procesamiento RAG behavioral
    - Ledger soberano
    - Auditoría SAMU
    """
    
    VERSION = "1.0.0"
    
    def __init__(self, lacho_api: Optional[LACHOAPI] = None):
        self.lacho = lacho_api or LACHOAPI()
        self.ledger: List[LedgerEntry] = []
        self.rag_index: List[Dict] = []
    
    def validate_grammar(self, text: str, context: Optional[Dict] = None) -> IMVResult:
        """
        Validación completa con IMV
        
        Usa LACHOAPI.validate_syntax y agrega validación IMV.
        """
        import time
        t0 = time.time()
        
        # Validación base LACHO
        lacho_result = self.lacho.validate_syntax(text)
        
        # Validación IMV adicional
        imv_valid = self._imv_validation(text, lacho_result)
        
        # Score behavioral RAG
        behavioral_score = self._calculate_behavioral_score(text, lacho_result)
        
        # Auditoría SAMU
        audit_passed = self._audit_samu(text, lacho_result)
        
        # Tiempo de procesamiento
        processing_time = (time.time() - t0) * 1000
        
        return IMVResult(
            lacho_result=lacho_result,
            imv_valid=imv_valid,
            behavioral_score=behavioral_score,
            ledger_recorded=False,  # Se registra después
            audit_passed=audit_passed,
            processing_time_ms=processing_time
        )
    
    def _imv_validation(self, text: str, lacho_result: ValidationResult) -> bool:
        """Validación específica IMV"""
        if not lacho_result.is_valid:
            return False
        
        # Verificar presencia de verbos soberanos
        verbs = [t for t in lacho_result.tokens if t.type.value == "verb"]
        if not verbs:
            return False
        
        return True
    
    def _calculate_behavioral_score(self, text: str, lacho_result: ValidationResult) -> float:
        """Calcula score behavioral RAG"""
        base_score = lacho_result.lacho_score
        
        # Bonus por patrones reconocidos
        if any(t.value.lower() in ["trust", "foundation"] for t in lacho_result.tokens):
            base_score += 0.1
        
        return min(1.0, base_score)
    
    def _audit_samu(self, text: str, lacho_result: ValidationResult) -> bool:
        """Auditoría SAMU simplificada"""
        # Verificar conflictos básicos
        return lacho_result.is_valid and len(lacho_result.errors) == 0
    
    def process_rag(self, query: str) -> RAGResponse:
        """
        Procesamiento RAG behavioral
        
        Busca en CORPUS y aplica patrones behavioral.
        """
        # Simulación de búsqueda RAG
        matches = []
        for doc in self.rag_index:
            if any(term in query.lower() for term in doc.get("terms", [])):
                matches.append(doc)
        
        return RAGResponse(
            query=query,
            corpus_matches=matches[:5],  # Top 5
            behavioral_patterns=["pattern1", "pattern2"],
            suggestions=[f"Sugerencia para: {query}"],
            confidence=0.85 if matches else 0.5
        )
    
    def record_ledger(self, transaction: Dict[str, Any]) -> LedgerEntry:
        """
        Registro en ledger soberano
        
        Inmutable, verificable, soberano.
        """
        import hashlib
        import time
        
        entry = LedgerEntry(
            timestamp=time.time(),
            transaction_type=transaction.get("type", "unknown"),
            data=transaction,
            hash="",  # Se calcula después
            valid=True
        )
        
        # Calcular hash
        data_str = str(entry.timestamp) + str(entry.data)
        entry.hash = hashlib.sha256(data_str.encode()).hexdigest()[:16]
        
        self.ledger.append(entry)
        return entry
    
    def get_ledger_stats(self) -> Dict[str, Any]:
        """Estadísticas del ledger"""
        return {
            "total_entries": len(self.ledger),
            "valid_entries": sum(1 for e in self.ledger if e.valid),
            "last_hash": self.ledger[-1].hash if self.ledger else None
        }
    
    def chat(self, message: str) -> Dict[str, Any]:
        """
        Chat soberano
        
        Procesa mensaje y retorna respuesta.
        """
        # Validar
        imv_result = self.validate_grammar(message)
        
        # Procesar RAG
        rag = self.process_rag(message)
        
        # Generar respuesta
        response = f"Procesado: {message} (Score: {imv_result.lacho_result.lacho_score:.2f})"
        
        return {
            "response_content": response,
            "sovereign_verified": imv_result.imv_valid,
            "processing_time_ms": imv_result.processing_time_ms,
            "behavioral_score": imv_result.behavioral_score
        }
    
    def get_version(self) -> str:
        """Versión de DIRIMEAPI"""
        return self.VERSION
    
    def get_capabilities(self) -> List[str]:
        """Capacidades de DIRIMEAPI"""
        return [
            "validate_grammar",
            "process_rag",
            "record_ledger",
            "chat",
            "get_ledger_stats"
        ]


# Singleton
_dirime_api = None

def get_dirime_api(lacho_api=None) -> DIRIMEAPI:
    """Obtiene instancia singleton de DIRIMEAPI"""
    global _dirime_api
    if _dirime_api is None:
        _dirime_api = DIRIMEAPI(lacho_api)
    return _dirime_api


if __name__ == "__main__":
    # Prueba de integración
    from lacho_api import LACHOAPI
    
    lacho = LACHOAPI()
    dirime = DIRIMEAPI(lacho)
    
    # Validar
    result = dirime.validate_grammar("verifica [scope] --[As de Guía]")
    print(f"IMV Valid: {result.imv_valid}, Score: {result.behavioral_score:.2f}")
    
    # Chat
    chat_result = dirime.chat("TRUST FOUNDATION =><= .. verifica .. [scope]")
    print(f"Chat: {chat_result['response_content']}")
