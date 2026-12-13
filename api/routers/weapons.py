from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session as DBSession

from api.dependencies import get_db
from api.schemas.weapon import WeaponResponse, WeaponCreate, WeaponUpdate
from services.weapons import (
    get_weapon_by_id, 
    get_all_weapons,
    create_weapon as create_weapon_service,
    update_weapon as update_weapon_service,
    delete_weapon as delete_weapon_service
)
from services.traits import get_trait_by_id

router = APIRouter(
    prefix="/weapons",
    tags=["Weapons"]
)

# CREATE a new Weapon record.
@router.post("/", response_model=WeaponResponse, status_code=201)
def create_weapon_endpoint(
    weapon_data: WeaponCreate,
    db: DBSession = Depends(get_db)
):
    # Resolve submitted Trait IDs into SQLAlchemy Trait objects.
    trait_objects = []

    for trait_id in weapon_data.tags:
        trait = get_trait_by_id(db, trait_id)

        if trait is None:
            raise HTTPException(
                status_code=404,
                detail=f"Trait with ID {trait_id} does not exist."
            )

        trait_objects.append(trait)

    # Create the Weapon using the existing service.
    try:
        new_weapon = create_weapon_service(
            db=db,
            name=weapon_data.name,
            description=weapon_data.description,
            weapon_class=weapon_data.weapon_class,
            weapon_type=weapon_data.weapon_type,
            range_increment=weapon_data.range_increment,
            hands=weapon_data.hands,
            base_damage=weapon_data.base_damage,
            partial_damage=weapon_data.partial_damage,
            crit_damage=weapon_data.crit_damage,
            weight=weapon_data.weight,
            price=weapon_data.price,
            traits=trait_objects
        )

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

    if new_weapon is None:
        raise HTTPException(
            status_code=409,
            detail="A Weapon with that name already exists."
        )

    return new_weapon

# GET all Weapon records.
@router.get("/", response_model=list[WeaponResponse])
def read_all_weapons_endpoint(db: DBSession = Depends(get_db)):
    weapons = get_all_weapons(db)

    if not weapons:
        raise HTTPException(
            status_code=404,
            detail="No Weapons found."
        )
    
    return weapons

# GET one Weapon record by its ID.
@router.get("/{weapon_id}", response_model=WeaponResponse)
def read_weapon_by_id_endpoint(
    weapon_id: int,
    db: DBSession = Depends(get_db)
):
    weapon = get_weapon_by_id(db, weapon_id)

    if weapon is None:
        raise HTTPException(
            status_code=404,
            detail="Weapon not found."
        )

    return weapon

# UPDATE an existing Weapon record.
@router.patch("/{weapon_id}", response_model=WeaponResponse)
def update_weapon_endpoint(
    weapon_id: int,
    weapon_data: WeaponUpdate,
    db: DBSession = Depends(get_db)
):
    # Check whether the Weapon exists
    weapon = get_weapon_by_id(db, weapon_id)

    if weapon is None:
        raise HTTPException(
            status_code=404,
            detail="Weapon not found."
        )

    # Extract only fields explicitly provided by the user
    updates = weapon_data.model_dump(exclude_unset=True)

    # Resolve Trait IDs into Tag objects
    if "traits" in updates:
        trait_ids = updates.pop("traits")

        if trait_ids is None:
            raise HTTPException(
                status_code=422,
                detail="Traits must be provided as a list."
            )

        trait_objects = []

        for trait_id in trait_ids:
            trait = get_trait_by_id(db, trait_id)

            if trait is None:
                raise HTTPException(
                    status_code=404,
                    detail=f"Trait with ID {trait_id} does not exist."
                )

            trait_objects.append(trait)

        updates["traits"] = trait_objects

    # Pass the updates to the service layer
    try:
        updated_weapon = update_weapon_service(
            db,
            weapon_id,
            **updates
        )
    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

    if updated_weapon is None:
        raise HTTPException(
            status_code=409,
            detail="Updated Weapon cannot have the same name as another Weapon."
        )

    return updated_weapon

# DELETE a Weapon Record.
@router.delete("/{weapon_id}", status_code=204)
def delete_weapon_endpoint(
    weapon_id: int,
    db: DBSession = Depends(get_db)
):
    deleted = delete_weapon_service(db, weapon_id)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Weapon not found."
        )

    return None
