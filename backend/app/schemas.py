from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class OrganizationCreate(BaseModel):
    name: str
    contact_email: str

class OrganizationResponse(BaseModel):
    id: int
    name: str
    api_key: str
    contact_email: str
    created_at: datetime
    
    class Config:
        from_attributes = True

class ClientBase(BaseModel):
    client_id: str
    hostname: str
    platform: str

class ClientResponse(ClientBase):
    id: int
    organization_id: int
    last_seen: datetime
    is_online: bool
    
    class Config:
        from_attributes = True