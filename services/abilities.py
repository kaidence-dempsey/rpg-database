"""
Service functions for creating, retrieving, updating, and deleting
Ability records from the database.
"""

from models.ability import Ability
from models.tag import Tag
from services.disciplines import get_discipline_by_id
from sqlalchemy.exc import IntegrityError

#-----------
# CREATE
#----------
def create_ability(
    db,
    name, 
    effect,
    has_roll,
    partial_effect, 
    crit_effect, 
    xp_cost, 
    ap_cost, 
    momentum_cost,
    resource_type,
    resource_cost, 
    discipline_id,
    tags # A list of Tag objects
):
    """
    Creates a new Ability record in the database.

    Args:
        db: SQLAlchemy session.
        name: Name of the new Ability.
        effect: The primary effect of the Ability. If has_roll is True, this represents the effect on a normal success.
        has_roll: Whether the Ability requires a dice roll. If True, effect represents the result of a successful roll.
        partial_effect: The effect on a partial success, or None if has_roll is False.
        crit_effect: The effect on a critical success, or None if has_roll is False.
        xp_cost: The required XP value to purchase the Ability.
        ap_cost: The required AP to spend to use the Ability. Can be None.
        momentum_cost: The required Momentum to spend to use the Ability. Can be None.
        resource_type: The type of resource expended when the Ability is used. Can be None.
        resource_cost: The amount of resource_type that is spent when the Ability is used. Is None if resource_type is None.
        discipline_id: The primary key of an existing Discipline associated with the Ability.
        tags: A list of Tag objects associated with the Ability.

    Returns:
        The newly created Ability object, or None if an ability with the same name already exists, or the associated Discipline doesn't exist.
    """
    #--------------------------------------
    # REQUIRED FIELDS INPUT VALIDITY CHECK.
    #--------------------------------------
    # whitespace, "", and None are all invalid.
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Name must be a non-empty string.")

    if not isinstance(effect, str) or not effect.strip():
        raise ValueError("Effect must be a non-empty string.")

    if not isinstance(has_roll, bool):
        raise ValueError("Whether the ability requires a roll must be True or False.")

    if partial_effect is not None and (not isinstance(partial_effect, str) or not partial_effect.strip()):
        raise ValueError("Partial effect must be a non-empty string or None.")

    if crit_effect is not None and (not isinstance(crit_effect, str) or not crit_effect.strip()):
        raise ValueError("Crit effect must be a non-empty string or None.")

    if (
        not isinstance(xp_cost, int) 
        or isinstance(xp_cost, bool)
        or not isinstance(ap_cost, int)
        or isinstance(ap_cost, bool)
        or not isinstance(momentum_cost, int)
        or isinstance(momentum_cost, bool)
    ):
        raise ValueError("Costs must be integers.")

    valid_resource_types = {None, "blood", "resolve", "resonance"}

    if resource_type not in valid_resource_types:
        raise ValueError("Resource type must be None, 'blood', 'resolve', or 'resonance'.")

    if resource_cost is not None and (not isinstance(resource_cost, int) or isinstance(resource_cost, bool)):
        raise ValueError("Resource Cost must be None or of type integer.")

    if not isinstance(discipline_id, int) or isinstance(discipline_id, bool):
        raise ValueError("Discipline ID must be an integer.")
    
    #-----------------------
    # VERIFY BUSINESS LOGIC.
    #-----------------------
    
    if has_roll and (partial_effect is None or crit_effect is None):
        raise ValueError("Abilities with rolls require partial and critical effects.")

    if not has_roll and (partial_effect is not None or crit_effect is not None):
        raise ValueError("Abilities without rolls cannot have partial or critical effects.")

    if xp_cost < 1:
        raise ValueError("XP Cost must be greater than 0. ")

    if ap_cost < 0 :
        raise ValueError("AP Cost must be 0 or greater.")

    if momentum_cost < 0:
        raise ValueError("Momentum Cost must be 0 or greater.")
    
    if resource_type is not None and (resource_cost is None or resource_cost < 1):
        raise ValueError("A resource type requires a resource cost greater than 0.")

    if resource_type is None and resource_cost is not None:
        raise ValueError("A resource cost requires a resource type.")

    if get_discipline_by_id(db, discipline_id) is None:
        raise ValueError("Discipline ID is invalid.")

    # CREATION OF ABILITY OBJECT
    ability = Ability(
        name=name.title(),
        effect=effect,
        has_roll=has_roll,
        partial_effect=partial_effect,
        crit_effect=crit_effect,
        xp_cost=xp_cost,
        ap_cost=ap_cost,
        momentum_cost=momentum_cost,
        resource_type=resource_type,
        resource_cost=resource_cost,
        discipline_id=discipline_id,
    )  

    # ADD ASSOCIATED TAGS
    ability.tags = tags

    # ADD UNLESS NAME IS ALREADY PRESENT IN DATABASE.
    db.add(ability)
    try:
        db.commit()
        db.refresh(ability)
        return ability
    
    except IntegrityError:
        db.rollback()
        return None
    
#-----------
# READ ALL
#-----------
def get_all_abilities(db):
    """
    Retrieves all Ability records in the database.

    Args:
        db: SQLAlchemy session.
    
    Returns:
        A list of all Ability objects. Returns an empty list if no
        abilities exist.
    """
    return db.query(Ability).order_by(Ability.name).all()
   
#-----------
# READ ONE/MANY
#-----------
def get_ability_by_id(db,ability_id):
    """
    Retrieves an Ability record by its ID.

    Args:
        db: SQLAlchemy session.
        ability_id: Primary key of the Ability record.

    Returns:
        The matching Ability object, or None if not found.
    """
    return db.query(Ability).filter(Ability.id == ability_id).first()

def get_ability_by_name(db,name):
    """
    Retrieves an Ability record by its name.

    Args:
        db: SQLAlchemy session.
        name: Name of the Ability (case-insensitive).

    Returns:
        The matching Ability object, or None if not found.
    """ 
    return db.query(Ability).filter(Ability.name.ilike(name)).first()

def get_abilities_matching_any_tag(db,tag_names):
    """
    Retrieves all Ability records that match at least one of the specified Tags.

    Args:
        db: SQLAlchemy session.
        tag_names: A list of Tag names to search for.
    
    Returns:
        A list of all Ability objects containing at least one matching Tags. Returns an empty list if no
        matching Abilities are found.
    """
    return db.query(Ability).join(Ability.tags).filter(Tag.name.in_(tag_names)).order_by(Ability.name).distinct().all()

def get_abilities_by_discipline(db, discipline_id):
    """
    Retrieves all Ability records with the specified discipline_id.

    Args:
        db: SQLAlchemy session.
        discipline_id: The primary key of the specified Discipline record.

    Returns:
        A list of all Ability objects matching the discipline_id. Returns an empty list if no matching Abilities are found.
    """
    return db.query(Ability).filter(Ability.discipline_id == discipline_id).order_by(Ability.name).all()

#-----------
# UPDATE
#-----------
def update_ability(db, ability_id, **kwargs):
    """
    Updates an existing Ability record

    Args:
        db: SQLAlchemy session.
        ability_id: The primary key of the Ability record.
        **kwargs: Fields to update. Valid fields include:
            - name: New name of the Ability.
            - effect: New primary effect of the Ability. If has_roll is True, this represents the effect on a normal success.
            - has_roll: Whether the Ability requires a dice roll. If True, effect represents the result of a successful roll.
            - partial_effect: New effect on a partial success, or None if has_roll is False.
            - crit_effect: New effect on a critical success, or None if has_roll is False.
            - xp_cost: New required XP value to purchase the Ability.
            - ap_cost: New required AP to spend to use the Ability. Can be None.
            - momentum_cost: New required Momentum to spend to use the Ability. Can be None.
            - resource_type: New type of resource expended when the Ability is used. Can be None.
            - resource_cost: New amount of resource_type that is spent when the Ability is used. Is None if resource_type is None.
            - discipline_id: New primary key of an existing Discipline associated with the Ability.
            - tags: New list of Tag objects to be associated with the Ability. 

    Returns:
        The updated Ability object, or None if not found, or the updated name already exists.

    Raises:
        ValueError: If an invalid field is provided in kwargs.
    """
    ability = db.query(Ability).filter(Ability.id == ability_id).first()
  
    if not ability:
        return None

    #-----------------------
    # VALIDATE FIELD NAMES
    #-----------------------    
    allowed_fields = {
        "name", 
        "effect",
        "has_roll", 
        "partial_effect", 
        "crit_effect", 
        "xp_cost",
        "ap_cost",
        "momentum_cost",
        "resource_type",
        "resource_cost",
        "discipline_id",
        "tags"
    }

    for key in kwargs:
        if key not in allowed_fields:
            raise ValueError(f"Invalid field: {key}")

    #---------------------------------------------
    # VALIDATE INPUTS AND UPDATE PROVIDED FIELDS
    #---------------------------------------------          
    valid_resource_types = {None, "blood", "resolve", "resonance"}
    for key, value in kwargs.items():
        if value == "":
            continue

        if key in {"name", "effect"}:
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{key.title()} must be a non-whitespace string.")           

        if key in {"xp_cost","ap_cost","momentum_cost", "discipline_id"}:
            if not isinstance(value, int) or isinstance(value, bool):
                raise ValueError(f"{key.title()} must be an integer.")

        if key in {"partial_effect", "crit_effect"}:
            if value is not None and (not isinstance(value, str) or not value.strip()):
                raise ValueError(f"{key.title()} must be a non-empty string or None.")
        
        if key == "has_roll":
            if not isinstance(value, bool):
                raise ValueError("Whether the ability requires a roll must be True or False.")

        valid_resource_types = {None, "blood", "resolve", "resonance"}

        if key == "resource_type":
            if value not in valid_resource_types:
                raise ValueError("Resource type must be None, 'blood', 'resolve', or 'resonance'.")

        if key == "resource_cost":
            if value is not None and (not isinstance(value, int) or isinstance(value,bool)):
                raise ValueError("Resource Cost must be None or of type integer.")                 


        if key == "tags":
            if not isinstance(value, list):
                raise ValueError("Tags must be provided as a list.")

            if not all(isinstance(tag, Tag) for tag in value):
                raise ValueError("Tags must contain valid Tag objects.")

            ability.tags = value
            continue

        setattr(ability,key,value)

    #-----------------------------------
    # RESULTING FIELD LOGIC VALIDATION
    #-----------------------------------
    if ability.has_roll and (ability.partial_effect is None or ability.crit_effect is None):
        db.rollback()
        raise ValueError("Abilities with rolls require partial and critical effects.")

    if not ability.has_roll and (ability.partial_effect is not None or ability.crit_effect is not None):
        db.rollback()
        raise ValueError("Abilities without rolls cannot have partial or critical effects.")

    if ability.xp_cost < 1:
        db.rollback()
        raise ValueError("XP Cost must be greater than 0.")

    if ability.ap_cost < 0:
        db.rollback()
        raise ValueError("AP Cost must be 0 or greater.")

    if ability.momentum_cost < 0:
        db.rollback()
        raise ValueError("Momentum Cost must be 0 or greater.")

    if ability.resource_type is not None and (ability.resource_cost is None or ability.resource_cost < 1):
        db.rollback()
        raise ValueError("A resource type requires a resource cost.")

    if ability.resource_type is None and ability.resource_cost is not None:
        db.rollback()
        raise ValueError("A resource cost requires a resource type.")

    if get_discipline_by_id(db, ability.discipline_id) is None:
        db.rollback()
        raise ValueError("Discipline ID is invalid. ")

    # UPDATE UNLESS ENTERED UPDATED NAME IS ALREADY PRESENT IN DATABASE.  
    try:
        db.commit()
        db.refresh(ability)
        return ability
    
    except IntegrityError:
        db.rollback()
        return None

#----------
# DELETE
#----------
def delete_ability(db, ability_id):
    """
    Deletes an existing Ability record.

    Args:
        db: SQLAlchemy session.
        ability_id: The primary key of the Ability record.
    
    Returns:
        True if the Ability was successfully deleted, or False if it was not found.
    """
    ability = db.query(Ability).filter(Ability.id == ability_id).first()

    if not ability:
        return False

    # Remove all tag associations.
    ability.tags.clear()
    db.delete(ability)
    db.commit()

    return True