from typing import List

from pydantic import BaseModel


class FootprintScanRequest(BaseModel):
    targets: List[str]


class FootprintFlag(BaseModel):
    target: str
    severity: str
    issues: List[str]
    recommended_actions: List[str]


class FootprintScanResponse(BaseModel):
    summary: str
    flags: List[FootprintFlag]
