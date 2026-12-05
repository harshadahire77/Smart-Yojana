
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    HttpUrl,
    model_validator,
)


class SchemeSource(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    data_source_id: Literal[
        "myscheme",
        "nsp",
        "mahadbt",
        "pm-kisan",
        "pm-vishwakarma",
        "data-gov-in",
    ]

    source_name: str = Field(min_length=1)
    source_url: HttpUrl


class SchemeRecord(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    id: str = Field(
        min_length=1,
        max_length=150,
        pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$",
    )

    name: str = Field(min_length=1)
    description: str = Field(min_length=1)

    category: str = Field(min_length=1)

    ministry: str | None = None
    department: str | None = None

    scope: Literal["central", "state"]

    state: str | None = None

    benefits: str | None = None

    official_url: HttpUrl

    application_url: HttpUrl | None = None

    sources: list[SchemeSource] = Field(
        min_length=1
    )

    @model_validator(mode="after")
    def validate_scope(self):

        if self.scope == "state" and not self.state:
            raise ValueError(
                "State is required for state schemes"
            )

        return self


def normalize_scheme(raw: dict):

    record = SchemeRecord.model_validate(raw)

    data = record.model_dump(mode="json")

    data["category"] = data["category"].strip().title()

    # New imports remain drafts until reviewed.

    data["is_active"] = False
    data["is_verified"] = False

    return data
