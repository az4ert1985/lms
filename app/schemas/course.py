from pydantic import BaseModel, ConfigDict, Field


class CourseCreate(BaseModel):
    department_id: int
    title: str = Field(min_length=1, max_length=255)
    description: str = Field(default="", max_length=10000)


class CourseUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=10000)


class CourseResponse(BaseModel):
    id: int
    department_id: int
    title: str
    description: str

    model_config = ConfigDict(from_attributes=True)
