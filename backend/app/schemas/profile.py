
from decimal import Decimal
from typing import Optional, Literal

from pydantic import BaseModel, Field, ConfigDict


class ProfileUpdate(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    full_name: Optional[str] = Field(
        default=None, max_length=100
    )

    age: Optional[int] = Field(
        default=None, ge=0, le=120
    )

    gender: Optional[str] = Field(
        default=None, max_length=30
    )

    state: Optional[str] = Field(
        default=None, max_length=100
    )

    district: Optional[str] = Field(
        default=None, max_length=100
    )

    occupation: Optional[str] = Field(
        default=None, max_length=100
    )

    education: Optional[str] = Field(
        default=None, max_length=100
    )

    annual_income: Optional[Decimal] = Field(
        default=None,
        ge=0,
        max_digits=14,
        decimal_places=2,
    )

    social_category: Optional[str] = Field(
        default=None, max_length=50
    )

    disability_status: Optional[bool] = None

    preferred_language: Literal[
        "en", "hi", "mr"
    ] = "en"

    interest: Optional[str] = Field(
        default=None, max_length=100
    )
