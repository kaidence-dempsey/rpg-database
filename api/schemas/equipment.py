from pydantic import BaseModel, ConfigDict, Field

class EquipmentCreate(BaseModel):
    name: str
    description: str
    weight: int = Field(gt=0)
    price: int = Field(gt=0)

class EquipmentUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    weight: int | None = Field(default=None,gt=0)
    price: int | None = Field(default=None,gt=0)

class EquipmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str
    weight: int = Field(gt=0)
    price: int = Field(gt=0)