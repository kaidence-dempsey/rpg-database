from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session as DBSession

from api.dependencies import get_db
from api.schemas.equipment import EquipmentResponse, EquipmentCreate, EquipmentUpdate
from services.equipments import (
    get_equipment_by_id,
    get_all_equipment,
    create_equipment as create_equipment_service,
    update_equipment as update_equipment_service,
    delete_equipment as delete_equipment_service
)

router = APIRouter(
    prefix="/equipments",
    tags=["Equipments"]
)

# CREATE a new Equipment record.
@router.post("/", response_model=EquipmentResponse, status_code=201)
def create_equipment_endpoint(
    equipment_data: EquipmentCreate,
    db: DBSession = Depends(get_db)
):
    try:
        new_equipment = create_equipment_service(
            db=db,
            name=equipment_data.name,
            description=equipment_data.description,
            weight=equipment_data.weight,
            price=equipment_data.price

        )

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

    if new_equipment is None:
        raise HTTPException(
            status_code=409,
            detail="An Equipment with that name already exists."
        )

    return new_equipment

# GET all Equipment records.
@router.get("/", response_model=list[EquipmentResponse])
def read_all_equipment_endpoint(db: DBSession = Depends(get_db)):
    equipments = get_all_equipment(db)

    if not equipments:
        raise HTTPException(
            status_code=404,
            detail="No Equipment found."
        )
    
    return equipments

# GET one Equipment record by its ID.
@router.get("/{equipment_id}", response_model=EquipmentResponse)
def read_equipment_by_id_endpoint(
    equipment_id: int,
    db: DBSession = Depends(get_db)
):
    equipment = get_equipment_by_id(db, equipment_id)

    if equipment is None:
        raise HTTPException(
            status_code=404,
            detail="Equipment not found."
        )

    return equipment

# UPDATE an existing Equipment record.
@router.patch("/{equipment_id}", response_model=EquipmentResponse)
def update_equipment_endpoint(
    equipment_id: int,
    equipment_data: EquipmentUpdate,
    db: DBSession = Depends(get_db)
):
    # Check whether the Equipment exists
    equipment = get_equipment_by_id(db, equipment_id)

    if equipment is None:
        raise HTTPException(
            status_code=404,
            detail="Equipment not found."
        )

    # Extract only fields explicitly provided by the user
    updates = equipment_data.model_dump(exclude_unset=True)

    # Pass the updates to the service layer
    try:
        updated_equipment = update_equipment_service(
            db,
            equipment_id,
            **updates
        )
    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

    if updated_equipment is None:
        raise HTTPException(
            status_code=409,
            detail="Updated Equipment cannot have the same name as another Equipment."
        )

    return updated_equipment

# DELETE an Equipment Record.
@router.delete("/{equipment_id}", status_code=204)
def delete_equipment_endpoint(
    equipment_id: int,
    db: DBSession = Depends(get_db)
):
    deleted = delete_equipment_service(db, equipment_id)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Equipment not found."
        )

    return None