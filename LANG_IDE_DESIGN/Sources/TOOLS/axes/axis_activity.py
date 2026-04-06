from TOOLS.axes.axis_base import AxisBase
from typing import List

class ActivityAxis(AxisBase):
    name = "ACTIVITY"
    scalar_min = 0.80
    keywords = ["ACTIVITY", "workflow", "process", "execute", "automate", "task", "UF"]
    def _check_violations(self, content: str) -> List[str]:
        return []
