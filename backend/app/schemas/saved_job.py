from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class SavedJobBase(BaseModel):
    job_id: str
    title: str
    company: str
    location: Optional[str] = None
    url: Optional[str] = None
    meta: Optional[str] = Field(None, alias="metadata")  # external name is 'metadata'


class SavedJobCreate(SavedJobBase):
    pass


class SavedJobUpdate(BaseModel):
    notes: Optional[str] = None


class SavedJobRead(SavedJobBase):
    id: int
    created_at: datetime
    
    model_config = {
        "from_attributes": True,
        "populate_by_name": True,
    }
