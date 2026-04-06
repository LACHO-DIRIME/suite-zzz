from TOOLS.axes.axis_base import AxisBase
from typing import List

class StackingAxis(AxisBase):
    name = "STACKING"
    scalar_min = 0.85
    keywords = ["STACKING", "cristal", "UF", "stack", "build", "consolidate", "layer"]
    def _check_violations(self, content: str) -> List[str]:
        return []
