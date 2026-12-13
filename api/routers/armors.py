from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session as DBSession

from api.dependencies import get_db
from api.schemas.armor import ArmorResponse, ArmorCreate, ArmorUpdate
from services.armors import (
    get_armor_by_id, 
    get_all_armor,
    create_armor as create_armor_service,
    update_armor as update_armor_service,
    delete_armor as delete_armor_service
)
from services.traits import get_trait_by_id

router = APIRouter(
    prefix="/armors",
    tags=["Armor"]
)

# CREATE a new Armor record.
@router.post("/", response_model=ArmorResponse, status_code=201)
def create_armor_endpoint(
    armor_data: ArmorCreate,
    db: DBSession = Depends(get_db)
):
    # Resolve submitted Trait IDs into SQLAlchemy Trait objects.
    trait_objects = []

    for trait_id in armor_data.tags:
        trait = get_trait_by_id(db, trait_id)

        if trait is None:
            raise HTTPException(
                status_code=404,
                detail=f"Trait with ID {trait_id} does not exist."
            )

        trait_objects.append(trait)

    # Create the Armor using the existing service.
    try:
        new_armor = create_armor_service(
            db=db,
            name=armor_data.name,
            description=armor_data.description,
            armor_type=armor_data.armor_type,
            dr=armor_data.dr,
            move_penalty=armor_data.move_penalty,
            weight=armor_data.weight,
            price=armor_data.price,
            traits=trait_objects
        )

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

    if new_armor is None:
        raise HTTPException(
            status_code=409,
            detail="An Armor with that name already exists."
        )

    return new_armor

# GET all Armor records.
@router.get("/", response_model=list[ArmorResponse])
def read_all_armors_endpoint(db: DBSession = Depends(get_db)):
    armors = get_all_armor(db)

    if not armors:
        raise HTTPException(
            status_code=404,
            detail="No Armor found."
        )
    
    return armors

# GET one Armor record by its ID.
@router.get("/{armor_id}", response_model=ArmorResponse)
def read_armor_by_id_endpoint(
    armor_id: int,
    db: DBSession = Depends(get_db)
):
    armor = get_armor_by_id(db, armor_id)

    if armor is None:
        raise HTTPException(
            status_code=404,
            detail="Armor not found."
        )

    return armor

# UPDATE an existing Armor record.
@router.patch("/{armor_id}", response_model=ArmorResponse)
def update_armor_endpoint(
    armor_id: int,
    armor_data: ArmorUpdate,
    db: DBSession = Depends(get_db)
):
    # Check whether the Armor exists
    armor = get_armor_by_id(db, armor_id)

    if armor is None:
        raise HTTPException(
            status_code=404,
            detail="Armor not found."
        )

    # Extract only fields explicitly provided by the user
    updates = armor_data.model_dump(exclude_unset=True)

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
        updated_armor = update_armor_service(
            db,
            armor_id,
            **updates
        )
    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

    if updated_armor is None:
        raise HTTPException(
            status_code=409,
            detail="Updated Armor cannot have the same name as another Armor."
        )

    return updated_armor

# DELETE an Armor Record.
@router.delete("/{armor_id}", status_code=204)
def delete_armor_endpoint(
    armor_id: int,
    db: DBSession = Depends(get_db)
):
    deleted = delete_armor_service(db, armor_id)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Armor not found."
        )

    return None
