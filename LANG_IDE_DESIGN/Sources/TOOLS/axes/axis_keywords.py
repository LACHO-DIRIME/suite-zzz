from TOOLS.axes.axis_base import AxisBase
from typing import List

class KeywordsAxis(AxisBase):
    name = "KEYWORDS"
    scalar_min = 0.75
    keywords = [
        "keyword", "token", "lexeme", "identifier", "symbol",
        "BM25", "RAG", "corpus", "index", "search"
    ]
    def _check_violations(self, content: str) -> List[str]:
        return []
