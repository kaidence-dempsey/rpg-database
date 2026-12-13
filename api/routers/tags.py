from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session as DBSession

from api.dependencies import get_db
from api.schemas.tag import TagResponse, TagCreate, TagUpdate
from services.tags import (
    get_tag_by_id,
    get_all_tags,
    create_tag as create_tag_service,
    update_tag as update_tag_service,
    delete_tag as delete_tag_service
)

router = APIRouter(
    prefix="/tags",
    tags=["Tags"]
)

# CREATE a new Tag record.
@router.post("/", response_model=TagResponse, status_code=201)
def create_tag_endpoint(
    tag_data: TagCreate,
    db: DBSession = Depends(get_db)
):
    try:
        new_tag = create_tag_service(
            db=db,
            name=tag_data.name
        )

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

    if new_tag is None:
        raise HTTPException(
            status_code=409,
            detail="A Tag with that name already exists."
        )

    return new_tag

# GET all Tag records.
@router.get("/", response_model=list[TagResponse])
def read_all_tags_endpoint(db: DBSession = Depends(get_db)):
    tags = get_all_tags(db)

    if not tags:
        raise HTTPException(
            status_code=404,
            detail="No Tags found."
        )
    
    return tags

# GET one Tag record by its ID.
@router.get("/{tag_id}", response_model=TagResponse)
def read_tag_by_id_endpoint(
    tag_id: int,
    db: DBSession = Depends(get_db)
):
    tag = get_tag_by_id(db, tag_id)

    if tag is None:
        raise HTTPException(
            status_code=404,
            detail="Tag not found."
        )

    return tag

# UPDATE an existing Tag record.
@router.patch("/{tag_id}", response_model=TagResponse)
def update_tag_endpoint(
    tag_id: int,
    tag_data: TagUpdate,
    db: DBSession = Depends(get_db)
):
    # Check whether the Tag exists
    tag = get_tag_by_id(db, tag_id)

    if tag is None:
        raise HTTPException(
            status_code=404,
            detail="Tag not found."
        )

    # Extract only fields explicitly provided by the user
    updates = tag_data.model_dump(exclude_unset=True)

    # Pass the updates to the service layer
    try:
        updated_tag = update_tag_service(
            db,
            tag_id,
            **updates
        )
    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

    if updated_tag is None:
        raise HTTPException(
            status_code=409,
            detail="Updated Tag cannot have the same name as another Tag."
        )

    return updated_tag

# DELETE a Tag Record.
@router.delete("/{tag_id}", status_code=204)
def delete_tag_endpoint(
    tag_id: int,
    db: DBSession = Depends(get_db)
):
    deleted = delete_tag_service(db, tag_id)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Tag not found."
        )

    return None