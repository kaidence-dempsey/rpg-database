from pydantic import BaseModel, ConfigDict

class TagCreate(BaseModel):
    name: str

class TagUpdate(BaseModel):
    name: str | None = None

class TagResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str