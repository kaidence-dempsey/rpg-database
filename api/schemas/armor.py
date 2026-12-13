from pydantic import BaseModel, ConfigDict, Field
from enum import Enum
from api.schemas.trait import TraitResponse

class ArmorType(str, Enum):
    LIGHT = "light"
    MEDIUM = "medium"
    HEAVY = "heavy"

class ArmorCreate(BaseModel):
    name: str
    description: str
    armor_type: ArmorType
    dr: int = Field(gt=0)
    move_penalty: int = Field(ge=0)
    weight: int = Field(ge=0)
    price: int = Field(ge=0)
    traits: list[int] = Field(default_factory=list)

class ArmorUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    armor_type: ArmorType | None = None
    dr: int | None = Field(default=None,gt=0)
    move_penalty: int | None = Field(default=None,ge=0)
    weight: int | None = Field(default=None,gt=0)
    price: int | None = Field(default=None,gt=0)
    traits: list[int] | None = None

class ArmorResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str
    armor_type: ArmorType
    dr: int = Field(gt=0)
    move_penalty: int = Field(ge=0)
    weight: int = Field(gt=0)
    price: int = Field(gt=0)
    traits: list[TraitResponse]