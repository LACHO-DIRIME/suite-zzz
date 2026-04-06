"""
SEUDOCODIGO Integration Bridge for 10197210DRM IMV System
Bridges the existing SEUDOCODIGO corpus with the new IMV architecture
Maintains alias consistency between legacy and modern systems
"""

import os
from pathlib import Path
from typing import Dict, List, Any
from IMV.core.aliases import apply_aliases, mask_dict, ALIAS_MAP


class SeudocodigoBridge:
    """Bridge between SEUDOCODIGO corpus and 10197210DRM IMV system"""
    
    def __init__(self):
        self.seudocodigo_path = Path("/media/Personal/CLUSTER-FERIA_TUE24-03/SEUDOCODIGO")
        self.indices_path = self.seudocodigo_path / "INDICES"
        
    def validate_alias_consistency(self) -> Dict[str, Any]:
        """Validate that SEUDOCODIGO aliases match IMV aliases"""
        indices_file = self.indices_path / "INDICES_GAPS_PROTECTOR_INTEGRADOR.txt"
        
        if not indices_file.exists():
            return {
                "status": "error",
                "message": "SEUDOCODIGO indices file not found",
                "path": str(indices_file)
            }
        
        # Read SEUDOCODIGO aliases
        seudocodigo_aliases = {}
        content = indices_file.read_text(encoding='utf-8')
        
        for line in content.split('\n'):
            line = line.strip()
            # Handle both formats: [ALIAS_MAP:10197216LCH=>10197216LCH] and [ALIAS_MAP:10197216LCH=>10197216LCH] // comment
            if '[ALIAS_MAP:' in line and '=>' in line:
                # Extract the part between [ALIAS_MAP: and ]
                start = line.find('[ALIAS_MAP:') + 11
                end = line.find(']', start)
                if end > start:
                    mapping = line[start:end]
                    if '=>' in mapping:
                        key, value = mapping.split('=>')
                        seudocodigo_aliases[key.strip()] = value.strip()
        
        # Compare with IMV aliases
        imv_aliases = ALIAS_MAP
        differences = {}
        
        # Check for missing aliases in IMV
        for key, value in seudocodigo_aliases.items():
            if key not in imv_aliases:
                differences[f"missing_in_imv_{key}"] = value
            elif imv_aliases[key] != value:
                differences[f"mismatch_{key}"] = {
                    "seudocodigo": value,
                    "imv": imv_aliases[key]
                }
        
        # Check for extra aliases in IMV
        for key, value in imv_aliases.items():
            if key not in seudocodigo_aliases:
                differences[f"extra_in_imv_{key}"] = value
        
        return {
            "status": "success",
            "seudocodigo_count": len(seudocodigo_aliases),
            "imv_count": len(imv_aliases),
            "differences": differences,
            "is_consistent": len(differences) == 0
        }
    
    def import_indices_gaps(self) -> Dict[str, Any]:
        """Import and process INDICES_GAPS_PROTECTOR_INTEGRADOR.txt"""
        indices_file = self.indices_path / "INDICES_GAPS_PROTECTOR_INTEGRADOR.txt"
        
        if not indices_file.exists():
            return {
                "status": "error",
                "message": "Indices file not found"
            }
        
        content = indices_file.read_text(encoding='utf-8')
        
        # Parse sections and content
        sections = {}
        current_section = None
        section_content = []
        
        for line in content.split('\n'):
            line_stripped = line.strip()
            # Check for section headers: ## ══ SECTION NAME ═══════════════════════════════════════════
            if line_stripped.startswith('## ') and '══' in line_stripped:
                # Save previous section if exists
                if current_section and section_content:
                    sections[current_section] = '\n'.join(section_content)
                
                # Extract section name between ## ══ and the ending ══
                start = line_stripped.find('## ') + 3
                end = line_stripped.find(' ══', start)
                if end > start:
                    current_section = line_stripped[start:end].strip()
                else:
                    current_section = line_stripped[3:].strip()
                section_content = []
            elif current_section and line_stripped:
                section_content.append(line_stripped)
        
        # Don't forget the last section
        if current_section and section_content:
            sections[current_section] = '\n'.join(section_content)
        
        return {
            "status": "success",
            "sections": sections,
            "total_lines": len(content.split('\n')),
            "file_size": len(content.encode('utf-8'))
        }
    
    def get_lexical_keywords(self) -> Dict[str, Any]:
        """Get lexical keywords from SEUDOCODIGO for integration"""
        keywords_files = [
            "KEYWORDS_AXIS_LEXOGRAFICAS_GAPS_TECNICOS.txt",
            "KEYWORDS_CONTEXTOS_OPERATIVOS_MODULARES.txt",
            "INDICE_TEMATICO_LEXICO_SUPABASE_CLOUDFLARE.txt"
        ]
        
        keywords_data = {}
        
        for filename in keywords_files:
            file_path = self.seudocodigo_path / filename
            if file_path.exists():
                content = file_path.read_text(encoding='utf-8')
                keywords_data[filename] = {
                    "exists": True,
                    "size": len(content),
                    "lines": len(content.split('\n')),
                    "preview": content[:200] + "..." if len(content) > 200 else content
                }
            else:
                keywords_data[filename] = {
                    "exists": False,
                    "path": str(file_path)
                }
        
        return {
            "status": "success",
            "keywords_files": keywords_data,
            "total_files": len([f for f in keywords_data.values() if f["exists"]])
        }
    
    def prepare_corpus_integration(self) -> Dict[str, Any]:
        """Prepare SEUDOCODIGO corpus for 10197210DRM integration"""
        # Check corpus structure
        corpus_dirs = ["_lawcode", "INDICES"]
        corpus_status = {}
        
        for dir_name in corpus_dirs:
            dir_path = self.seudocodigo_path / dir_name
            corpus_status[dir_name] = {
                "exists": dir_path.exists(),
                "is_directory": dir_path.is_dir() if dir_path.exists() else False,
                "path": str(dir_path)
            }
            if dir_path.exists():
                files = list(dir_path.rglob("*.txt"))
                corpus_status[dir_name]["file_count"] = len(files)
                corpus_status[dir_name]["total_size"] = sum(f.stat().st_size for f in files)
        
        return {
            "status": "success",
            "corpus_status": corpus_status,
            "integration_ready": all(status["exists"] for status in corpus_status.values())
        }


# Global bridge instance
seudocodigo_bridge = SeudocodigoBridge()
