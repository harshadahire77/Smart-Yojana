
from pydantic import (
    BaseModel,
    ConfigDict,
    StrictBool,
)


class DocumentUpdate(BaseModel):

    model_config = ConfigDict(
        extra="forbid"
    )

    completed: StrictBool
