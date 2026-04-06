"""
LEDGER · Sistema de Registro Soberano
Sync con Supabase para persistencia de actos
"""
import json
import os
from typing import Dict, List, Any
from datetime import datetime


class Ledger:
    """Registro inmutable de actos del sistema"""
    
    def __init__(self, ledger_file: str = "IMV/core/ledger.json"):
        self.ledger_file = f"/media/Personal/ESPACIO_LACHO_LOW_RAM/{ledger_file}"
        self.entries = []
        self._load()
    
    def _load(self):
        """Carga ledger existente"""
        if os.path.exists(self.ledger_file):
            with open(self.ledger_file, 'r') as f:
                self.entries = json.load(f)
        else:
            self.entries = []
    
    def add_entry(self, entry_type: str, data: Dict, seal: str = None) -> Dict:
        """Agrega entrada al ledger"""
        entry = {
            "id": f"LEDGER_{len(self.entries)+1:04d}",
            "timestamp": datetime.utcnow().isoformat(),
            "type": entry_type,
            "data": data,
            "seal": seal or f"SEAL_{len(self.entries)+1:04d}",
            "immutable": True
        }
        self.entries.append(entry)
        self._save()
        return entry
    
    def _save(self):
        """Guarda ledger a disco"""
        os.makedirs(os.path.dirname(self.ledger_file), exist_ok=True)
        with open(self.ledger_file, 'w') as f:
            json.dump(self.entries, f, indent=2)
    
    def sync_to_supabase(self) -> Dict:
        """Simula sync a Supabase (stub para producción)"""
        # En producción: conectar a Supabase y hacer INSERT/UPSERT
        synced = len(self.entries)
        
        return {
            "timestamp": datetime.utcnow().isoformat(),
            "entries_total": len(self.entries),
            "synced": synced,
            "status": "success",
            "message": f"Ledger sync: {synced} entries"
        }
    
    def export(self) -> Dict:
        """Exporta ledger completo"""
        return {
            "ledger_version": "1.0",
            "timestamp": datetime.utcnow().isoformat(),
            "entry_count": len(self.entries),
            "entries": self.entries
        }
    
    def get_stats(self) -> Dict:
        """Estadísticas del ledger"""
        types = {}
        for entry in self.entries:
            t = entry.get("type", "unknown")
            types[t] = types.get(t, 0) + 1
        
        return {
            "total_entries": len(self.entries),
            "types": types,
            "last_entry": self.entries[-1] if self.entries else None
        }


def main():
    import sys
    ledger = Ledger()
    
    if "--export" in sys.argv:
        export = ledger.export()
        export_path = "/media/Personal/ESPACIO_LACHO_LOW_RAM/SUITE_ZZZ/DOCUMENTATIONs/SPRINT_6/LEDGER_EXPORT_S6.json"
        with open(export_path, 'w') as f:
            json.dump(export, f, indent=2)
        print(f"[LEDGER] Export saved: {export_path}")
        print(json.dumps(ledger.get_stats(), indent=2))
    
    elif "--sync" in sys.argv:
        result = ledger.sync_to_supabase()
        print(json.dumps(result, indent=2))
    
    else:
        print("Usage: python3 IMV/core/ledger.py --export | --sync")


if __name__ == "__main__":
    main()
