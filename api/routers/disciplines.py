from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session as DBSession

from api.dependencies import get_db
from api.schemas.discipline import DisciplineResponse, DisciplineCreate, DisciplineUpdate
from services.disciplines import (
    get_discipline_by_id, 
    get_all_disciplines,
    create_discipline as create_discipline_service,
    update_discipline as update_discipline_service,
    delete_discipline as delete_discipline_service
)

router = APIRouter(
    prefix="/disciplines",
    tags=["Disciplines"]
)

# CREATE a new Discipline record.
@router.post("/", response_model=DisciplineResponse, status_code=201)
def create_discipline_endpoint(
    discipline_data: DisciplineCreate,
    db: DBSession = Depends(get_db)
):

    # Create the Discipline using the existing service.
    try:
        new_discipline = create_discipline_service(
            db=db,
            name=discipline_data.name,
            description=discipline_data.description,
            anima=discipline_data.anima,
            philosophy=discipline_data.philosophy
        )

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

    if new_discipline is None:
        raise HTTPException(
            status_code=409,
            detail="A Discipline with that name already exists."
        )

    return new_discipline

# GET all Discipline records.
@router.get("/", response_model=list[DisciplineResponse])
def read_all_disciplines_endpoint(db: DBSession = Depends(get_db)):
    disciplines = get_all_disciplines(db)

    if not disciplines:
        raise HTTPException(
            status_code=404,
            detail="No Disciplines found."
        )
    
    return disciplines

# GET one Discipline record by its ID.
@router.get("/{discipline_id}", response_model=DisciplineResponse)
def read_discipline_by_id_endpoint(
    discipline_id: int,
    db: DBSession = Depends(get_db)
):
    discipline = get_discipline_by_id(db, discipline_id)

    if discipline is None:
        raise HTTPException(
            status_code=404,
            detail="Discipline not found."
        )

    return discipline

# UPDATE an existing Discipline record.
@router.patch("/{discipline_id}", response_model=DisciplineResponse)
def update_discipline_endpoint(
    discipline_id: int,
    discipline_data: DisciplineUpdate,
    db: DBSession = Depends(get_db)
):
    # Check whether the Discipline exists
    discipline= get_discipline_by_id(db, discipline_id)

    if discipline is None:
        raise HTTPException(
            status_code=404,
            detail="Discipline not found."
        )

    # Extract only fields explicitly provided by the user
    updates = discipline_data.model_dump(exclude_unset=True)

    # Pass the updates to the service layer
    try:
        updated_discipline = update_discipline_service(
            db,
            discipline_id,
            **updates
        )
    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

    if updated_discipline is None:
        raise HTTPException(
            status_code=409,
            detail="Updated Discipline cannot have the same name as another Discipline."
        )

    return updated_discipline

# DELETE a Discipline Record.
@router.delete("/{discipline_id}", status_code=204)
def delete_discipline_endpoint(
    discipline_id: int,
    db: DBSession = Depends(get_db)
):
    deleted = delete_discipline_service(db, discipline_id)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Discipline not found."
        )

    return None