from TOOLS.axes.axis_base import AxisBase
from typing import List
import re

class CJKAxis(AxisBase):
    name = "CJK"
    scalar_min = 0.70
    keywords = ["空", "聽", "數", "MU", "KU", "WU", "soberano", "CJK", "unicode", "U+"]

    def _check_violations(self, content: str) -> List[str]:
        violations = []
        # Detectar CJK mal codificado
        if "\\u" in content and "CJK" in content.upper():
            violations.append("CJK encoding issue detected")
        return violations

    def _has_cjk(self, content: str) -> bool:
        return bool(re.search(r'[\u4e00-\u9fff]', content))
