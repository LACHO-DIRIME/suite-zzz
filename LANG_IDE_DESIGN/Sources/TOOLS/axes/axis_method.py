from TOOLS.axes.axis_base import AxisBase
from typing import List

class MethodAxis(AxisBase):
    name = "METHOD"
    scalar_min = 0.80
    keywords = ["METHOD", "equation", "calculate", "algorithm", "operator", "formal", "math"]
    def _check_violations(self, content: str) -> List[str]:
        return []
