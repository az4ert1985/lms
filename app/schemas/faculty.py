from pydantic import BaseModel, ConfigDict, Field


class FacultyCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: str = Field(default="", max_length=10000)


class FacultyResponse(FacultyCreate):
    id: int
    model_config = ConfigDict(from_attributes=True)
