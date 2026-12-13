from pydantic import BaseModel, ConfigDict

class DisciplineCreate(BaseModel):
    name: str
    description: str
    anima: bool
    philosophy: str | None

class DisciplineUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    anima: bool | None = None
    philosophy: str | None = None

class DisciplineResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str
    anima: bool
    philosophy: str | None