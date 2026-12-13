from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session as DBSession

from api.dependencies import get_db
from api.schemas.ability import AbilityResponse, AbilityCreate, AbilityUpdate
from services.abilities import (
    get_ability_by_id, 
    get_all_abilities,
    create_ability as create_ability_service,
    update_ability as update_ability_service,
    delete_ability as delete_ability_service
)
from services.tags import get_tag_by_id

router = APIRouter(
    prefix="/abilities",
    tags=["Abilities"]
)

# CREATE a new Ability record.
@router.post("/", response_model=AbilityResponse, status_code=201)
def create_ability_endpoint(
    ability_data: AbilityCreate,
    db: DBSession = Depends(get_db)
):
    # Resolve submitted Tag IDs into SQLAlchemy Tag objects.
    tag_objects = []

    for tag_id in ability_data.tags:
        tag = get_tag_by_id(db, tag_id)

        if tag is None:
            raise HTTPException(
                status_code=404,
                detail=f"Tag with ID {tag_id} does not exist."
            )

        tag_objects.append(tag)

    # Create the Ability using the existing service.
    try:
        new_ability = create_ability_service(
            db=db,
            name=ability_data.name,
            effect=ability_data.effect,
            has_roll=ability_data.has_roll,
            partial_effect=ability_data.partial_effect,
            crit_effect=ability_data.crit_effect,
            xp_cost=ability_data.xp_cost,
            ap_cost=ability_data.ap_cost,
            momentum_cost=ability_data.momentum_cost,
            resource_type=ability_data.resource_type,
            resource_cost=ability_data.resource_cost,
            discipline_id=ability_data.discipline_id,
            tags=tag_objects
        )

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

    if new_ability is None:
        raise HTTPException(
            status_code=409,
            detail="An Ability with that name already exists."
        )

    return new_ability


# GET all Ability records.
@router.get("/", response_model=list[AbilityResponse])
def read_all_abilities_endpoint(db: DBSession = Depends(get_db)):
    abilities = get_all_abilities(db)

    if not abilities:
        raise HTTPException(
            status_code=404,
            detail="No Abilities found."
        )
    
    return abilities

# GET one Ability record by its ID.
@router.get("/{ability_id}", response_model=AbilityResponse)
def read_ability_by_id_endpoint(
    ability_id: int,
    db: DBSession = Depends(get_db)
):
    ability = get_ability_by_id(db, ability_id)

    if ability is None:
        raise HTTPException(
            status_code=404,
            detail="Ability not found."
        )

    return ability

# UPDATE an existing Ability record.
@router.patch("/{ability_id}", response_model=AbilityResponse)
def update_ability_endpoint(
    ability_id: int,
    ability_data: AbilityUpdate,
    db: DBSession = Depends(get_db)
):
    # Check whether the Ability exists
    ability = get_ability_by_id(db, ability_id)

    if ability is None:
        raise HTTPException(
            status_code=404,
            detail="Ability not found."
        )

    # Extract only fields explicitly provided by the user
    updates = ability_data.model_dump(exclude_unset=True)

    # Resolve Tag IDs into Tag objects
    if "tags" in updates:
        tag_ids = updates.pop("tags")

        if tag_ids is None:
            raise HTTPException(
                status_code=422,
                detail="Tags must be provided as a list."
            )

        tag_objects = []

        for tag_id in tag_ids:
            tag = get_tag_by_id(db, tag_id)

            if tag is None:
                raise HTTPException(
                    status_code=404,
                    detail=f"Tag with ID {tag_id} does not exist."
                )

            tag_objects.append(tag)

        updates["tags"] = tag_objects

    # Pass the updates to the service layer
    try:
        updated_ability = update_ability_service(
            db,
            ability_id,
            **updates
        )
    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

    if updated_ability is None:
        raise HTTPException(
            status_code=409,
            detail="Updated Ability cannot have the same name as another Ability."
        )

    return updated_ability

# DELETE an Ability Record.
@router.delete("/{ability_id}", status_code=204)
def delete_ability_endpoint(
    ability_id: int,
    db: DBSession = Depends(get_db)
):
    deleted = delete_ability_service(db, ability_id)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Ability not found."
        )

    return None