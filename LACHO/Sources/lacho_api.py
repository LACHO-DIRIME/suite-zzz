"""
lacho_api.py - API Atómica de LACHO
Átomo fundamental del ecosistema - Capa 0

PRINCIPIO: LACHO es el protón atómico - indispensable pero no determinante absoluto.
Todos los FORKS deben implementar esta API mínima.
"""

from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import re


class TokenType(Enum):
    """Tipos de tokens CHCL/LACHO"""
    VERB = "verb"
    NOUN = "noun"
    SCOPE = "scope"
    KNOT = "knot"
    ALIAS = "alias"
    MODIFIER = "modifier"
    UNKNOWN = "unknown"


@dataclass
class Token:
    """Token LACHO fundamental"""
    type: TokenType
    value: str
    position: int
    line: int = 0
    confidence: float = 1.0


@dataclass
class ValidationResult:
    """Resultado de validación LACHO"""
    is_valid: bool
    tokens: List[Token]
    errors: List[str]
    warnings: List[str]
    lacho_score: float  # 0.0 - 1.0


@dataclass
class GlossaryEntry:
    """Entrada del glosario LACHO"""
    term: str
    definition: str
    language: str  # ES, EN, ZH
    category: str
    aliases: List[str]
    confidence: float


class LACHOAPI:
    """
    API Atómica de LACHO - Capa 0
    
    Esta es la API mínima que todos los FORKS deben implementar.
    Es el protón atómico del ecosistema: indispensable pero no determinante absoluto.
    """
    
    VERSION = "1.0.0"
    
    def __init__(self, glossary_path: Optional[str] = None):
        self.glossary: Dict[str, GlossaryEntry] = {}
        self.aliases: Dict[str, str] = {}
        self._load_base_glossary()
    
    def _load_base_glossary(self):
        """Carga el glosario base CHCL"""
        # Términos fundamentales CHCL
        base_terms = {
            "verifica": GlossaryEntry("verifica", "validar", "ES", "verb", ["check", "verify"], 1.0),
            "scope": GlossaryEntry("scope", "alcance", "EN", "noun", ["rango", "ámbito"], 1.0),
            "[": GlossaryEntry("[", "inicio de scope", "SYM", "knot", [], 1.0),
            "]": GlossaryEntry("]", "fin de scope", "SYM", "knot", [], 1.0),
        }
        self.glossary.update(base_terms)
    
    def validate_syntax(self, text: str) -> ValidationResult:
        """
        MÉTODO FUNDAMENTAL: Valida sintaxis CHCL/LACHO
        
        Este método debe ser implementado por TODOS los FORKS.
        Es la puerta de entrada al ecosistema LACHO.
        """
        tokens = self.parse_tokens(text)
        errors = []
        warnings = []
        
        # Validación básica
        if not text or not text.strip():
            errors.append("Texto vacío")
            return ValidationResult(False, [], errors, warnings, 0.0)
        
        # Validar balance de scopes
        open_scopes = sum(1 for t in tokens if t.value == "[")
        close_scopes = sum(1 for t in tokens if t.value == "]")
        if open_scopes != close_scopes:
            errors.append(f"Scopes desbalanceados: {open_scopes} abiertos, {close_scopes} cerrados")
        
        # Calcular score
        score = self._calculate_score(tokens, errors, warnings)
        
        return ValidationResult(
            is_valid=len(errors) == 0,
            tokens=tokens,
            errors=errors,
            warnings=warnings,
            lacho_score=score
        )
    
    def parse_tokens(self, text: str) -> List[Token]:
        """
        MÉTODO FUNDAMENTAL: Tokenización básica
        
        Convierte texto en tokens LACHO.
        """
        tokens = []
        words = re.findall(r'\S+', text)
        
        for i, word in enumerate(words):
            token_type = self._classify_token(word)
            tokens.append(Token(
                type=token_type,
                value=word,
                position=i,
                line=0,
                confidence=1.0 if token_type != TokenType.UNKNOWN else 0.5
            ))
        
        return tokens
    
    def _classify_token(self, word: str) -> TokenType:
        """Clasifica un token según su tipo"""
        # Scopes
        if word in ["[", "]"]:
            return TokenType.KNOT
        
        # Verbos comunes
        if word.lower() in ["verifica", "check", "valida", "procesa", "ejecuta"]:
            return TokenType.VERB
        
        # Modificadores
        if word.lower() in ["solo", "único", "exclusivo"]:
            return TokenType.MODIFIER
        
        # Alias (prefijo con $)
        if word.startswith("$"):
            return TokenType.ALIAS
        
        return TokenType.UNKNOWN
    
    def apply_alias(self, term: str) -> str:
        """
        MÉTODO FUNDAMENTAL: Resolución de alias
        
        Resuelve un alias a su término base.
        Ejemplo: $mon → monday, $tue → tuesday
        """
        # Alias predefinidos
        alias_map = {
            "$mon": "monday",
            "$tue": "tuesday",
            "$wed": "wednesday",
            "$thu": "thursday",
            "$fri": "friday",
            "$sat": "saturday",
            "$sun": "sunday",
        }
        
        # Alias personalizados
        if term in self.aliases:
            return self.aliases[term]
        
        return alias_map.get(term, term)
    
    def register_alias(self, alias: str, term: str):
        """Registra un nuevo alias"""
        self.aliases[alias] = term
    
    def get_glossary_term(self, term: str) -> Optional[GlossaryEntry]:
        """
        MÉTODO FUNDAMENTAL: Acceso al glosario
        
        Obtiene la entrada del glosario para un término.
        """
        # Buscar término directo
        if term in self.glossary:
            return self.glossary[term]
        
        # Buscar en aliases
        resolved = self.apply_alias(term)
        if resolved in self.glossary:
            return self.glossary[resolved]
        
        return None
    
    def add_glossary_entry(self, entry: GlossaryEntry):
        """Agrega entrada al glosario"""
        self.glossary[entry.term] = entry
    
    def _calculate_score(self, tokens: List[Token], errors: List[str], warnings: List[str]) -> float:
        """Calcula el score LACHO (0.0 - 1.0)"""
        if not tokens:
            return 0.0
        
        # Base score
        score = 1.0
        
        # Penalizar errores
        score -= len(errors) * 0.3
        
        # Penalizar warnings
        score -= len(warnings) * 0.1
        
        # Penalizar tokens desconocidos
        unknown = sum(1 for t in tokens if t.type == TokenType.UNKNOWN)
        score -= unknown * 0.05
        
        return max(0.0, min(1.0, score))
    
    def get_version(self) -> str:
        """Retorna versión de la API"""
        return self.VERSION
    
    def get_capabilities(self) -> List[str]:
        """Lista capacidades de esta implementación"""
        return [
            "validate_syntax",
            "parse_tokens",
            "apply_alias",
            "get_glossary_term"
        ]


# Singleton global
_lacho_api = None

def get_lacho_api() -> LACHOAPI:
    """Obtiene instancia singleton de LACHOAPI"""
    global _lacho_api
    if _lacho_api is None:
        _lacho_api = LACHOAPI()
    return _lacho_api


# Ejemplo de uso
if __name__ == "__main__":
    api = LACHOAPI()
    
    # Validar texto
    result = api.validate_syntax("verifica [scope] --[As de Guía]")
    print(f"Valid: {result.is_valid}, Score: {result.lacho_score}")
    
    # Usar alias
    day = api.apply_alias("$mon")
    print(f"$mon → {day}")
    
    # Tokenizar
    tokens = api.parse_tokens("valida [work] task")
    for t in tokens:
        print(f"Token: {t.value} ({t.type.value})")
