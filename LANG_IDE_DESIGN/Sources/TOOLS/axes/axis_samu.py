from TOOLS.axes.axis_base import AxisBase
from typing import List

class SamuAxis(AxisBase):
    name = "SAMU"
    scalar_min = 0.88
    keywords = ["SAMU", "audit", "log", "scalar", "RED-REGRET", "delibera", "cristal"]

    def _check_violations(self, content: str) -> List[str]:
        return ["UNLOGGED operation"] if "audit" not in content.lower() and "SAMU" in content else []
