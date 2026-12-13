from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session as DBSession

from api.dependencies import get_db
from api.schemas.trait import TraitResponse, TraitCreate, TraitUpdate
from services.traits import (
    get_trait_by_id, 
    get_all_traits,
    create_trait as create_trait_service,
    update_trait as update_trait_service,
    delete_trait as delete_trait_service
)

router = APIRouter(
    prefix="/traits",
    tags=["Traits"]
)

# CREATE a new Trait record.
@router.post("/", response_model=TraitResponse, status_code=201)
def create_trait_endpoint(
    trait_data: TraitCreate,
    db: DBSession = Depends(get_db)
):
    try:
        new_trait = create_trait_service(
            db=db,
            name=trait_data.name,
            effect=trait_data.effect
        )

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

    if new_trait is None:
        raise HTTPException(
            status_code=409,
            detail="A Trait with that name already exists."
        )

    return new_trait

# GET all Trait records.
@router.get("/", response_model=list[TraitResponse])
def read_all_traits_endpoint(db: DBSession = Depends(get_db)):
    traits = get_all_traits(db)

    if not traits:
        raise HTTPException(
            status_code=404,
            detail="No Traits found."
        )
    
    return traits

# GET one Trait record by its ID.
@router.get("/{trait_id}", response_model=TraitResponse)
def read_trait_by_id_endpoint(
    trait_id: int,
    db: DBSession = Depends(get_db)
):
    trait = get_trait_by_id(db, trait_id)

    if trait is None:
        raise HTTPException(
            status_code=404,
            detail="Trait not found."
        )

    return trait

# UPDATE an existing Trait record.
@router.patch("/{trait_id}", response_model=TraitResponse)
def update_trait_endpoint(
    trait_id: int,
    trait_data: TraitUpdate,
    db: DBSession = Depends(get_db)
):
    # Check whether the Trait exists
    trait = get_trait_by_id(db, trait_id)

    if trait is None:
        raise HTTPException(
            status_code=404,
            detail="Trait not found."
        )

    # Extract only fields explicitly provided by the user
    updates = trait_data.model_dump(exclude_unset=True)

    # Pass the updates to the service layer
    try:
        updated_trait = update_trait_service(
            db,
            trait_id,
            **updates
        )
    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

    if updated_trait is None:
        raise HTTPException(
            status_code=409,
            detail="Updated Trait cannot have the same name as another Trait."
        )

    return updated_trait

# DELETE a Trait Record.
@router.delete("/{trait_id}", status_code=204)
def delete_trait_endpoint(
    trait_id: int,
    db: DBSession = Depends(get_db)
):
    deleted = delete_trait_service(db, trait_id)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Trait not found."
        )

    return None