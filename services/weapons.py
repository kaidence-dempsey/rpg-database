"""
Service functions for creating, retrieving, updating, and deleting
Weapon records from the database.
"""

from models.weapon import Weapon
from models.trait import Trait
from sqlalchemy.exc import IntegrityError

#-----------
# CREATE 
#----------
def create_weapon(
    db,
    name,
    description,
    weapon_class,
    weapon_type,
    range_increment,
    hands,
    damage_type,
    base_damage,
    partial_damage,
    crit_damage,
    weight,
    price,
    traits # list[Trait]
    ):
    """
    Creates a new Weapon record in the database.

    Args:
        db: SQLAlchemy session.
        name: Name of the new Weapon.
        description: The description of the new Weapon.
        weapon_class: Whether the new Weapon is Simple or Martial.
        weapon_type: Whether the new Weapon is Melee or Ranged.
        range_increment: The range of the new Weapon, or None if the weapon_type is melee.
        hands: Whether the new Weapon uses one or two hands to wield.
        damage_type: Whether the new Weapon deals Slicing, Puncturing, or Crushing damage.
        base_damage: The amount of damage the new Weapon deals on a success.
        partial_damage: The amount of damage the new Weapon deals on a partial success.
        crit_damage: The amount of damage the new Weapon deals on a critical success.
        weight: The weight of the new Weapon (in lbs.).
        price: The price of the new Weapon.
        traits: A list of Trait objects associated with the new Weapon.

    Returns:
        The newly created Weapon object, or None if a weapon with the same name already exists.
    """
    #--------------------------------------
    # REQUIRED FIELDS INPUT VALIDITY CHECK.
    #--------------------------------------
    # whitespace, "", and None are all invalid.
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Name must be a non-empty string.")

    if not isinstance(description, str) or not name.strip():
        raise ValueError("Description must be a non-empty string.")

    valid_weapon_classes = {"simple", "martial"}
    valid_weapon_types = {"melee", "ranged"}

    if weapon_class not in valid_weapon_classes:
        raise ValueError("Weapon class must be simple or martial.")

    if weapon_type not in valid_weapon_types:
        raise ValueError("Weapon type must be melee or ranged.")

    if (not isinstance(range_increment, int) and range_increment is not None) or isinstance(range_increment, bool):
        raise ValueError("Range Increment must be an integer or None.")

    if not isinstance(hands, int) or isinstance(hands, bool):
        raise ValueError("Number of hands to wield must be 1 or 2.")

    valid_damage_types = {"slicing", "puncturing", "crushing"}

    if damage_type not in valid_damage_types:
        raise ValueError("Damage type must be slicing, puncturing, or crushing.")

    if (
        not isinstance(base_damage, int)
        or isinstance(base_damage, bool)
        or not isinstance(partial_damage, int)
        or isinstance(partial_damage, bool)
        or not isinstance(crit_damage, int)
        or isinstance(crit_damage, bool)
    ):
        raise ValueError("Damage must be an integer.")

    if (
        not isinstance(weight, int)
        or isinstance(weight, bool)
        or not isinstance(price, int)
        or isinstance(price, bool)
    ):
        raise ValueError("Value must be an integer.")

    #-----------------------
    # VERIFY BUSINESS LOGIC.
    #-----------------------
    if weapon_type == "melee" and range_increment is not None:
        raise ValueError("Melee weapons must have a range increment of None.")

    if weapon_type == "ranged" and range_increment is None:
        raise ValueError("Ranged weapons must have a range increment.")

    if hands < 1 or hands > 2:
        raise ValueError("Number of hands to wield a weapon must be 1 or 2.")

    if base_damage < 1:
        raise ValueError("Base damage must be greater than 0.")

    if partial_damage < 1:
        raise ValueError("Partial damage must be greater than 0.")

    if crit_damage < 1:
        raise ValueError("Critical damage must be greater than 0.")

    if weight < 0:
        raise ValueError("Weight must be 0 or greater.")

    if price < 0:
        raise ValueError("Price must be 0 or greater.")

    # CREATION OF WEAPON OBJECT
    weapon = Weapon(
        name=name.title(),
        description=description,
        weapon_class=weapon_class,
        weapon_type=weapon_type,
        range_increment=range_increment,
        hands=hands,
        damage_type=damage_type,
        base_damage=base_damage,
        partial_damage=partial_damage,
        crit_damage=crit_damage,
        weight=weight,
        price=price
    )

    # ADD ASSOCIATED TRAITS  
    weapon.traits = traits

    # ADD UNLESS NAME IS ALREADY PRESENT IN DATABASE
    db.add(weapon)
    try:
        db.commit()
        db.refresh(weapon)
        return weapon
    
    except IntegrityError:
         db.rollback()
         return None

#-----------
# READ ALL
#----------
def get_all_weapons(db):
    """
    Retrieves all Weapon records in the database.

    Args:
        db: SQLAlchemy session.
    
    Returns:
        A list of all Weapon objects. Returns an empty list if no
        weapons exist.
    """
    return db.query(Weapon).all()

#-----------
# READ ONE/MANY
#-----------
def get_weapon_by_id(db,weapon_id):
    """
    Retrieves an Weapon record by its ID.

    Args:
        db: SQLAlchemy session.
        weapon_id: Primary key of the Weapon record.

    Returns:
        The matching Weapon object, or None if not found.
    """
    return db.query(Weapon).filter(Weapon.id == weapon_id).first()

def get_weapon_by_name(db,name):
    """
    Retrieves an Weapon record by its name.

    Args:
        db: SQLAlchemy session.
        name: Name of the Weapon (case-insensitive).

    Returns:
        The matching Weapon object, or None if not found.
    """ 
    return db.query(Weapon).filter(Weapon.name.ilike(name)).first()

def get_weapons_matching_any_trait(db,trait_names):
    """
    Retrieves all Weapon records that match at least one of the specified Traits.

    Args:
        db: SQLAlchemy session.
        trait_names: A list of Trait names to search for.
    
    Returns:
        A list of all Weapon objects containing at least one matching Traits. Returns an empty list if no
        matching Weapons are found.
    """
    return db.query(Weapon).join(Weapon.traits).filter(Trait.name.in_(trait_names)).order_by(Weapon.name).distinct().all()

#----------
# UPDATE
#---------
def update_weapon(db,weapon_id,**kwargs):
    """
    Updates an existing Weapon record

    Args:
        db: SQLAlchemy session.
        weapon_id: The primary key of the Weapon record.
        **kwargs: Fields to update. Valid fields include:
            - name: New name of the Weapon.
            - description: The new description of the Weapon.
            - weapon_class: Whether the Weapon is Simple or Martial.
            - weapon_type: Whether the Weapon is Melee or Ranged.
            - range_increment: The new range of the Weapon, or None if the weapon_type is melee.
            - hands: Whether the Weapon uses one or two hands to wield.
            - damage_type: Whether the Weapon deals Slicing, Puncturing, or Crushing damage.
            - base_damage: The new amount of damage the Weapon deals on a success.
            - partial_damage: The new amount of damage the Weapon deals on a partial success.
            - crit_damage: The new amount of damage the Weapon deals on a critical success.
            - weight: The new weight of the Weapon (in lbs.).
            - price: The new price of the Weapon.

    Returns:
        The updated Weapon object, or None if the Weapon was not found or an IntegrityError occurs.

    Raises:
        ValueError: If an invalid field is provided in kwargs.
    """
    weapon = db.query(Weapon).filter(Weapon.id == weapon_id).first()

    if not weapon:
        return None

    #-----------------------
    # VALIDATE FIELD NAMES
    #-----------------------   
    allowed_fields = {
        "name",
        "description",
        "weapon_class",
        "weapon_type",
        "range_increment",
        "hands",
        "damage_type",
        "base_damage",
        "partial_damage",
        "crit_damage",
        "weight",
        "price",
    }

    for key in kwargs:
        if key not in allowed_fields:
            raise ValueError(f"Invalid Field: {key}")

    #---------------------------------------------
    # VALIDATE INPUTS AND UPDATE PROVIDED FIELDS
    #---------------------------------------------
    valid_weapon_classes = {"simple", "martial"}
    valid_weapon_types = {"melee", "ranged"}
    valid_damage_types = {"slicing", "puncturing", "crushing"}   
    for key, value in kwargs.items():
        if value == "":
            continue

        if key in {"name", "description"}:
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{key.title()} must be a non-whitespace string.")

        if key == "weapon_class":
            if value not in valid_weapon_classes:
                raise ValueError("Weapon class must be simple or martial.")

        if key == "weapon_type":
            if value not in valid_weapon_types:
                raise ValueError("Weapon type must be melee or ranged.")

        if key == "damage_type":
            if value not in valid_damage_types:
                raise ValueError("Damage type must be slicing, puncturing, or crushing.")

        if key in {"hands", "base_damage", "partial_damage", "crit_damage", "weight", "price"}:
            if not isinstance(value, int) or isinstance(value, bool):
                raise ValueError(f"{key.title()} must be an integer.")

        setattr(weapon,key,value)

    #-----------------------------------
    # RESULTING FIELD LOGIC VALIDATION
    #-----------------------------------  
    if weapon.weapon_type == "melee" and weapon.range_increment is not None:
        db.rollback()
        raise ValueError("Melee weapons must have a range increment of None.")

    if weapon.weapon_type == "ranged" and weapon.range_increment is None:
        db.rollback()
        raise ValueError("Ranged weapons must have a range increment.")

    if weapon.hands < 1 or weapon.hands > 2:
        db.rollback()
        raise ValueError("Number of hands to wield a weapon must be 1 or 2.")

    if weapon.base_damage < 1:
        db.rollback()
        raise ValueError("Base damage must be greater than 0.")

    if weapon.partial_damage < 1:
        db.rollback()
        raise ValueError("Partial damage must be greater than 0.")

    if weapon.crit_damage < 1:
        db.rollback()
        raise ValueError("Critical damage must be greater than 0.")

    if weapon.weight < 0:
        db.rollback()
        raise ValueError("Weight must be 0 or greater.")

    if weapon.price < 0:
        db.rollback()
        raise ValueError("Price must be 0 or greater.")
    
    # UPDATE UNLESS ENTERED UPDATED NAME IS ALREADY PRESENT IN DATABASE.   
    try:
        db.commit()
        db.refresh(weapon)
        return weapon
    
    except IntegrityError:
         db.rollback()
         return None

#----------
# DELETE
#----------
def delete_weapon(db, weapon_id):
    """
    Deletes an existing Weapon record.

    Args:
        db: SQLAlchemy session.
        weapon_id: The primary key of the Weapon record.
    
    Returns:
        True if the Weapon was successfully deleted, or False if it was not found.
    """
    weapon = db.query(Weapon).filter(Weapon.id == weapon_id).first()

    if not weapon:
        return False

    # Remove all trait associations.
    weapon.traits.clear()
    db.delete(weapon)
    db.commit()

    return True