from pydantic import BaseModel, ConfigDict, Field

class AbilityCreate(BaseModel):
    name: str
    effect: str
    has_roll: bool
    partial_effect: str | None
    crit_effect: str | None
    xp_cost: int = Field(gt=0)
    ap_cost: int = Field(ge=0)
    momentum_cost: int = Field(ge=0)
    resource_type: str | None
    resource_cost: int | None = Field(default=None, gt=0)
    discipline_id: int
    tags: list[int] = Field(default_factory=list)

class AbilityUpdate(BaseModel):
    name: str | None = None
    effect: str | None = None
    has_roll: bool | None = None
    partial_effect: str | None = None
    crit_effect: str | None = None
    xp_cost: int | None = Field(default=None, gt=0)
    ap_cost: int | None = Field(default=None, ge=0)
    momentum_cost: int | None = Field(default=None, ge=0)
    resource_type: str | None = None
    resource_cost: int | None = Field(default=None, gt=0)
    discipline_id: int | None = None
    tags: list[int] | None = None

class AbilityResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    effect: str
    has_roll: bool
    partial_effect: str | None
    crit_effect: str | None
    xp_cost: int = Field(gt=0)
    ap_cost: int| None = Field(default=None,ge=0) 
    momentum_cost: int | None = Field(default=None, ge=0)
    resource_type: str | None
    resource_cost: int| None = Field(default=None,gt=0) 
    discipline_id: int