from TOOLS.axes.axis_base import AxisBase
from typing import List

class SocialAxis(AxisBase):
    name = "SOCIAL"
    scalar_min = 0.80
    keywords = ["SOCIAL", "relay", "community", "node", "governance", "stream", "launch"]
    def _check_violations(self, content: str) -> List[str]:
        return []
