
from pydantic import BaseModel, Field


class JobDescriptionRequest(BaseModel):

    job_title: str = Field(
        min_length=2,
        max_length=150
    )

    job_description: str = Field(
        min_length=20,
        max_length=20000
    )
