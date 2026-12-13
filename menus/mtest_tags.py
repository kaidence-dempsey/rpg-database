import os
print("RUNNING FILE:", os.path.abspath(__file__))

from database import Session
from services.abilities import get_ability_by_id, update_ability
from services.tags import get_tag_by_id


def main():
    db = Session()

    try:
        # Select an existing Ability
        ability_id = int(input("Enter Ability ID: "))

        ability = get_ability_by_id(db, ability_id)

        if ability is None:
            print("Ability not found.")
            return

        print(f"\nCurrent tags: {[tag.name for tag in ability.tags]}")

        # Select tags to assign
        raw_tag_ids = input(
            "\nEnter Tag IDs separated by commas (e.g. 1, 2, 3): "
        )

        tag_ids = [
            int(tag_id.strip())
            for tag_id in raw_tag_ids.split(",")
            if tag_id.strip()
        ]

        # Resolve IDs into Tag objects
        tag_objects = []

        for tag_id in tag_ids:
            tag = get_tag_by_id(db, tag_id)

            if tag is None:
                print(f"Tag with ID {tag_id} not found.")
                return

            tag_objects.append(tag)

        # Update the Ability's tags
        updated_ability = update_ability(
            db,
            ability_id,
            tags=tag_objects
        )

        if updated_ability is None:
            print("Unable to update Ability.")
            return

        print("\nUpdated tags:")
        for tag in updated_ability.tags:
            print(f"- {tag.name}")

    finally:
        db.close()


if __name__ == "__main__":
    main()