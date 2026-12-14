
from datetime import datetime
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    model_validator,
)


# Module 10: User Schemas

class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(min_length=8)


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: EmailStr
    created_at: datetime


# Module 11: Calculation Schemas

CalculationType = Literal[
    "add",
    "sub",
    "multiply",
    "divide",
]


class CalculationCreate(BaseModel):
    a: float = Field(allow_inf_nan=False)
    b: float = Field(allow_inf_nan=False)
    type: CalculationType

    @model_validator(mode="after")
    def validate_calculation(self):
        if self.type == "divide" and self.b == 0:
            raise ValueError("Cannot divide by zero.")
        return self


class CalculationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    a: float
    b: float
    type: CalculationType
    result: float


# Module 13: JWT Authentication Schema

class TokenResponse(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"


# Final Project: Calculation Analytics

class CalculationAnalytics(BaseModel):
    total_calculations: int
    average_result: float | None
    average_operand: float | None
    favorite_operation: CalculationType | None
    operation_breakdown: dict[str, int]
    recent_calculations: list[CalculationRead]
