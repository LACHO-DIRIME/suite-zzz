from TOOLS.axes.axis_base import AxisBase
from typing import List

class WorkAxis(AxisBase):
    name = "WORK"
    scalar_min = 0.80
    keywords = ["WORK", "task", "complete", "produce", "output", "actuator", "result"]
    def _check_violations(self, content: str) -> List[str]:
        return []
