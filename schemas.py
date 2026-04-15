from pydantic import BaseModel
from typing import Optional

class ClientBase(BaseModel):
    name: str
    email: str
    age: int

class ClientCreate(ClientBase):
    pass

class ClientOut(ClientBase):
    id: int
    role: str

    class Config:
        from_attributes = True

class RiskBase(BaseModel):
    name: str
    severity: str

class RiskCreate(RiskBase):
    pass

class RiskOut(RiskBase):
    id: int

    class Config:
        from_attributes = True

class PolicyBase(BaseModel):
    policy_number: str
    sum_insured: float
    client_id: int

class PolicyCreate(PolicyBase):
    pass

class PolicyOut(PolicyBase):
    id: int

    class Config:
        from_attributes = True