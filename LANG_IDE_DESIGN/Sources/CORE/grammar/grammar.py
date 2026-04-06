"""
LANG_DESIGN_IDE — CORE/grammar/grammar.py
Formal grammar rules and BNF contracts. Phase 1 Step 3.
"""
from __future__ import annotations
import json
import sys
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional
sys.path.insert(0, str(Path(__file__).parent.parent.parent))


@dataclass
class GrammarRule:
    name: str
    pattern: list[str]
    optional: list[str] = field(default_factory=list)
    repeatable: bool = False
    description: str = ""


@dataclass
class GrammarSpec:
    lang_id: str
    version: str = "1.0"
    rules: list[GrammarRule] = field(default_factory=list)
    start_rule: str = "SENTENCE"
    keywords: list[str] = field(default_factory=list)
    operators: list[str] = field(default_factory=list)
    delimiters: list[str] = field(default_factory=list)

    def get_rule(self, name: str) -> Optional[GrammarRule]:
        for r in self.rules:
            if r.name == name:
                return r
        return None

    def add_rule(self, rule: GrammarRule):
        self.rules.append(rule)

    def to_bnf(self) -> str:
        lines = [f"# {self.lang_id} Grammar v{self.version}"]
        for r in self.rules:
            pat = " ".join(r.pattern)
            opt = (" [" + " ".join(r.optional) + "]") if r.optional else ""
            lines.append(f"{r.name} ::= {pat}{opt}")
        return "\n".join(lines)

    def to_dict(self) -> dict:
        return {
            "lang_id": self.lang_id, "version": self.version,
            "start_rule": self.start_rule,
            "keywords": self.keywords,
            "operators": self.operators,
            "delimiters": self.delimiters,
            "rules": [
                {"name": r.name, "pattern": r.pattern, "optional": r.optional,
                 "repeatable": r.repeatable, "description": r.description}
                for r in self.rules
            ]
        }


class GrammarLoader:
    @staticmethod
    def load_from_json(path: str) -> GrammarSpec:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        spec = GrammarSpec(
            lang_id=data["lang_id"],
            version=data.get("version", "1.0"),
            start_rule=data.get("start_rule", "SENTENCE"),
            keywords=data.get("keywords", []),
            operators=data.get("operators", []),
            delimiters=data.get("delimiters", []),
        )
        for rd in data.get("rules", []):
            spec.add_rule(GrammarRule(
                name=rd["name"], pattern=rd["pattern"],
                optional=rd.get("optional", []),
                repeatable=rd.get("repeatable", False),
                description=rd.get("description", "")
            ))
        return spec

    @staticmethod
    def load_from_bnf(path: str) -> GrammarSpec:
        spec = GrammarSpec(lang_id=Path(path).stem)
        for line in Path(path).read_text().splitlines():
            line = line.strip()
            if "::=" in line and not line.startswith("#"):
                name, _, rest = line.partition("::=")
                spec.add_rule(GrammarRule(name=name.strip(), pattern=rest.strip().split()))
        return spec

    @staticmethod
    def save_to_json(spec: GrammarSpec, path: str):
        Path(path).write_text(json.dumps(spec.to_dict(), indent=2, ensure_ascii=False))
