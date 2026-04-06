"""
Corpus Indexer Agent
Primer agente satelital del ecosistema LACHO
SPRINT 7 - S2
LOW_RAM optimized (Sprint 4 protocol)
"""

import os
import json
import hashlib
import gc
from datetime import datetime
from typing import Dict, List, Optional, Any
import sys

# Asegurar que podemos importar desde root
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sovereign_scheduler.scheduler import SessionStatus

# Sprint 4: LOW_RAM Protocol - Lotes pequeños
BATCH_SIZE = 50  # No mas de 50 items por vez en LOW_RAM


class CorpusIndexer:
    """
    Agente que indexa corpus soberano
    """

    def __init__(self, alias: str = "corpus_indexer"):
        self.alias = alias
        self.status = "IDLE"
        self.seal_active = False
        self.knowledge_base: Dict[str, Any] = {
            "terms_indexed": 0,
            "files_processed": 0,
            "domains": []
        }

    def index_corpus(self, corpus_path: str, extensions: List[str] = None) -> Dict:
        """
        Indexa archivos de corpus y retorna stats
        Sprint 4: Streaming por lotes pequenos (LOW_RAM)
        """
        if extensions is None:
            extensions = ['.json', '.md', '.txt']

        self.status = "WORKING"
        files_found = []
        terms = set()
        batch_count = 0

        try:
            for root, dirs, files in os.walk(corpus_path):
                # Sprint 4: R3 - Leer archivos en streaming
                for file in files:
                    if any(file.endswith(ext) for ext in extensions):
                        filepath = os.path.join(root, file)
                        
                        # Sprint 4: R5 - LOTES PEQUEÑOS (BATCH)
                        if batch_count >= BATCH_SIZE:
                            # Garbage collection entre lotes (R2)
                            gc.collect()
                            batch_count = 0
                        
                        files_found.append(filepath)
                        batch_count += 1

                        # Indexar contenido basico - streaming linea por linea
                        try:
                            with open(filepath, 'r', encoding='utf-8') as f:
                                # Sprint 4: R3 - No cargar todo en RAM
                                for line in f:
                                    words = self._extract_terms(line)
                                    terms.update(words)
                                    if len(terms) > 1000:  # Limitar memoria
                                        break
                        except Exception:
                            continue

        except Exception as e:
            self.status = "ERROR"
            return {"success": False, "error": str(e)}

        # Sprint 4: R2 - Garbage collection explicito
        gc.collect()

        # Actualizar knowledge base
        self.knowledge_base["terms_indexed"] = len(terms)
        self.knowledge_base["files_processed"] = len(files_found)
        self.knowledge_base["domains"] = list(set(
            os.path.basename(os.path.dirname(f)) for f in files_found[:100]  # Limitar
        ))

        self.status = "DONE"
        self.seal_active = True

        return {
            "success": True,
            "files": len(files_found),
            "terms": len(terms),
            "domains": self.knowledge_base["domains"]
        }

    def _extract_terms(self, content: str) -> List[str]:
        """Extraccion simple de terminos"""
        import re
        # Palabras de 4+ caracteres
        words = re.findall(r'\b[a-zA-Z_]{4,}\b', content)
        return list(set(words))[:100]  # Limitar a 100 terminos

    def get_status(self) -> Dict:
        return {
            "alias": self.alias,
            "status": self.status,
            "seal_active": self.seal_active,
            "knowledge_base": self.knowledge_base
        }

    def teach(self) -> Dict:
        """Metodo para LAST_DINNER - ensena lo aprendido"""
        return {
            "agent_alias": self.alias,
            "domain": "corpus_indexing",
            "knowledge": self.knowledge_base,
            "timestamp": datetime.utcnow().isoformat()
        }


def main():
    """Entry point para Heroku worker"""
    import time

    # Leer config de env
    path_id = os.environ.get("AGENT_PATH_ID", "PATH_001")
    sprint_id = os.environ.get("AGENT_SPRINT_ID", "S7")
    corpus_path = os.environ.get("CORPUS_PATH", "./corpus")

    print(f"[{datetime.utcnow().isoformat()}] CorpusIndexer starting...")
    print(f"  Path: {path_id}, Sprint: {sprint_id}")
    print(f"  Corpus: {corpus_path}")

    agent = CorpusIndexer()

    # Simular trabajo
    result = agent.index_corpus(corpus_path)

    print(f"  Result: {result}")
    print(f"  Seal: {agent.seal_active}")

    # TODO: Callback a Supabase sp_agent_sessions

    # Mantener vivo para Heroku (si es dyno worker)
    while True:
        time.sleep(60)
        print(f"[{datetime.utcnow().isoformat()}] Heartbeat...")


if __name__ == "__main__":
    main()
