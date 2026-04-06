from TOOLS.axes.axis_base import AxisBase
from typing import List

class CryptoAxis(AxisBase):
    name = "CRYPTO"
    scalar_min = 0.88
    keywords = ["CRYPTO", "hash", "encrypt", "sign", "verify", "seal", "NIST", "PQC"]

    def _check_violations(self, content: str) -> List[str]:
        return ["PLAIN_TEXT in CRYPTO"] if "password" in content.lower() else []
