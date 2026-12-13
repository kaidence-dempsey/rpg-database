from pydantic import BaseModel, ConfigDict

class TraitCreate(BaseModel):
    name: str
    effect: str

class TraitUpdate(BaseModel):
    name: str | None = None
    effect: str | None = None

class TraitResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    effect: str