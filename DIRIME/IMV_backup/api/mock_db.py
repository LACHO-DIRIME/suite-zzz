"""
Mock Database Handler para Notaria Endpoints
Proporciona fallback cuando la base de datos SQLite no está disponible
"""
import json
import time
import hashlib
from typing import Dict, List, Optional, Any
from dataclasses import dataclass

@dataclass
class MockTransaction:
    id: str
    type: str
    timestamp: float
    data: str
    hash: str
    verified: bool = True

class MockNotariaDB:
    """Base de datos simulada para operaciones notariales"""
    
    def __init__(self):
        self.transactions: Dict[str, MockTransaction] = {}
        self.counter = 1000
    
    def _generate_id(self, prefix: str) -> str:
        """Genera ID único con prefijo"""
        self.counter += 1
        return f"{prefix.upper()}-{int(time.time()*1000)}-{self.counter}"
    
    def _hash_content(self, content: str) -> str:
        """Genera hash SHA256 del contenido"""
        return hashlib.sha256(content.encode()).hexdigest()
    
    def insert_transaction(self, doc_type: str, data: Dict[str, Any]) -> MockTransaction:
        """Inserta una transacción simulada"""
        doc_id = self._generate_id(doc_type.upper())
        timestamp = time.time()
        data_json = json.dumps(data)
        hash_val = self._hash_content(data_json)
        
        transaction = MockTransaction(
            id=doc_id,
            type=doc_type,
            timestamp=timestamp,
            data=data_json,
            hash=hash_val,
            verified=True
        )
        
        self.transactions[doc_id] = transaction
        return transaction
    
    def find_transaction(self, doc_id: str) -> Optional[MockTransaction]:
        """Busca una transacción por ID"""
        return self.transactions.get(doc_id)
    
    def find_related_transactions(self, doc_id: str) -> List[MockTransaction]:
        """Busca transacciones relacionadas con un doc_id"""
        related = []
        for tx in self.transactions.values():
            if doc_id in tx.data or tx.id == doc_id:
                related.append(tx)
        return sorted(related, key=lambda x: x.timestamp)
    
    def certifica_documento(self, contenido: str, tipo: str = "DOCUMENTO", autor: str = "") -> MockTransaction:
        """Certifica un documento simulado"""
        data = {
            "contenido_hash": self._hash_content(contenido),
            "tipo": tipo,
            "autor": autor,
            "contenido": contenido[:100] + "..." if len(contenido) > 100 else contenido
        }
        return self.insert_transaction("CERTIFICA", data)
    
    def sella_documento(self, doc_id: str, metadata: Dict[str, Any] = None) -> Optional[MockTransaction]:
        """Sella un documento existente"""
        if not self.find_transaction(doc_id):
            return None
        
        data = {
            "doc_id": doc_id,
            "metadata": metadata or {},
            "sello_ts": time.time()
        }
        return self.insert_transaction("SELLA", data)
    
    def inmutabiliza_documento(self, doc_id: str, razon: str = "") -> Optional[MockTransaction]:
        """Inmutabiliza un documento existente"""
        if not self.find_transaction(doc_id):
            return None
        
        data = {
            "doc_id": doc_id,
            "razon": razon,
            "inmutabilizado_ts": time.time()
        }
        return self.insert_transaction("INMUTABILIZA", data)

# Instancia global del mock
_mock_db = MockNotariaDB()

def get_mock_db() -> MockNotariaDB:
    """Obtiene la instancia del mock database"""
    return _mock_db
    def get_all_transactions(self, limit: int = 100):
        return list(self.transactions.values())[:limit]

