from TOOLS.axes.axis_base import AxisBase
from typing import List

class GateAxis(AxisBase):
    name = "GATE"
    scalar_min = 0.82
    keywords = ["GATE", "filter", "block", "allow", "UF", "access", "control", "validate"]

    def _check_violations(self, content: str) -> List[str]:
        return ["BYPASS detected"] if "BYPASS" in content.upper() else []
