from __future__ import annotations
from pydantic import BaseModel, ConfigDict, Field, field_validator

class RegisterRequest(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    email: str = Field(min_length=5, max_length=254)
    password: str = Field(min_length=10, max_length=128)
    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        value = value.strip().lower()
        if "@" not in value or "." not in value.rsplit("@", 1)[-1]: raise ValueError("Enter a valid email address")
        return value

class LoginRequest(BaseModel):
    email: str
    password: str

class IndicatorInput(BaseModel):
    type: str
    value: str = Field(min_length=2, max_length=500)

class IncidentCreate(BaseModel):
    title: str = Field(min_length=5, max_length=140)
    description: str = Field(min_length=10, max_length=5000)
    category: str = Field(default="other", max_length=40)
    source_channel: str = Field(default="other", max_length=40)
    indicators: list[IndicatorInput] = Field(default_factory=list, max_length=30)

class ReviewRequest(BaseModel):
    decision: str
    note: str = Field(default="", max_length=1000)
    @field_validator("decision")
    @classmethod
    def valid_decision(cls, value: str) -> str:
        if value not in {"reviewed", "rejected"}: raise ValueError("Decision must be reviewed or rejected")
        return value

class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    email: str
    role: str
