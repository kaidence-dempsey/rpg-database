from pydantic import BaseModel, ConfigDict, Field
from enum import Enum
from typing import Literal
from api.schemas.trait import TraitResponse

class WeaponClass(str, Enum):
    SIMPLE = "simple"
    MARTIAL = "martial"

class WeaponType(str, Enum):
    MELEE = "melee"
    RANGED = "ranged"

class DamageType(str, Enum):
    PUNCTURING = "puncturing"
    CRUSHING = "crushing"
    SLICING = "slicing"

class WeaponCreate(BaseModel):
    name: str
    description: str
    weapon_class: WeaponClass
    weapon_type: WeaponType
    range_increment: int| None = Field(default=None,gt=0) 
    hands: Literal[1,2]
    damage_type: DamageType
    base_damage: int = Field(gt=0)
    partial_damage: int = Field(gt=0)
    crit_damage: int = Field(gt=0)
    weight: int = Field(gt=0)
    price: int = Field(gt=0)
    traits: list[int] = Field(default_factory=list)

class WeaponUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    weapon_class: WeaponClass | None = None
    weapon_type: WeaponType | None = None
    range_increment: int | None = Field(default=None, gt=0) 
    hands: Literal[1,2] | None = None
    damage_type: DamageType | None = None
    base_damage: int | None = Field(default=None,gt=0)
    partial_damage: int | None = Field(default=None,gt=0)
    crit_damage: int | None = Field(default=None,gt=0)
    weight: int | None = Field(default=None,gt=0)
    price: int | None = Field(default=None,gt=0)
    traits: list[int] | None = None

class WeaponResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str
    weapon_class: WeaponClass
    weapon_type: WeaponType
    range_increment: int| None = Field(default=None,gt=0) 
    hands: Literal[1,2]
    damage_type: DamageType
    base_damage: int = Field(gt=0)
    partial_damage: int = Field(gt=0)
    crit_damage: int = Field(gt=0)
    weight: int = Field(gt=0)
    price: int = Field(gt=0)
    traits: list[TraitResponse]