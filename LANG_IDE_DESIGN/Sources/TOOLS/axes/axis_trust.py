"""
TOOLS/axes/axis_trust.py
Eje TRUST — Foundation, scope, term, identidad soberana
Scalar min: 0.92
"""
from TOOLS.axes.axis_base import AxisBase, AxisResult
from typing import List


class TrustAxis(AxisBase):
    name = "TRUST"
    scalar_min = 0.92
    keywords = [
        "FOUNDATION", "scope", "term", "seal", "identity",
        "sovereign", "trust", "foundation", "TRUST",
    ]

    def _check_violations(self, content: str) -> List[str]:
        violations = []
        if "POLLUTE" in content.upper():
            violations.append("POLLUTE detected in TRUST context")
        if "MANIPULATE" in content.upper():
            violations.append("MANIPULATE detected in TRUST context")
        return violations
