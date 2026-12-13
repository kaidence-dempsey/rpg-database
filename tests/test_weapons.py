"""
Tests the Weapon service layer, including CRUD operations, validation, and relationship constraints.
"""

import pytest
from services import weapons

#-------------
# CREATE TESTS
#-------------
def test_create_weapon(db):
    """ Test that a new Weapon record can be created. """
    weapon = weapons.create_weapon(
        db=db,
        name = "Test Weapon",
        description = "Test description",
        weapon_class = "simple",
        weapon_type = "melee",
        range_increment = None,
        hands = 1,
        damage_type = "slicing",
        base_damage = 2,
        partial_damage = 1,
        crit_damage = 3,
        weight = 1,
        price = 10,
        traits = []
    )

    assert weapon.name == "Test Weapon"
    assert weapon.description == "Test description"
    assert weapon.weapon_class == "simple"
    assert weapon.weapon_type == "melee"
    assert weapon.range_increment is None
    assert weapon.hands == 1
    assert weapon.damage_type == "slicing"
    assert weapon.base_damage == 2
    assert weapon.partial_damage == 1
    assert weapon.crit_damage == 3
    assert weapon.weight == 1
    assert weapon.price == 10