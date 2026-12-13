# RPG Database
A Python and SQLAlchemy backend for managing the data and character options of a homebrew tabletop role-playing game system.

This project is being developed as a portfolio project to demonstrate Python development, relational database design, SQLAlchemy ORM usage, CRUD operations, application architecture, automated testing, and REST API development.

The eventual goal is to provide the backend for a web application where users can browse game content, create and manage characters, add homebrew content, and use an integrated dice roller.

## Current Status
**In active development — V1 implementation underway.**

The core database backend and service layer are implemented. Console-based CRUD functionality is available, and automated testing is being developed with pytest. Service tests for Disciplines, Tags, Traits, Equipment, and Abilities have been completed, with additional testing underway.

The FastAPI integration is also underway, providing a REST interface to the existing service layer. The initial API implementation that includes CRUD operations for each model is completed, with additional functionality to be added.

### Implemented
- SQLAlchemy ORM database models
- SQLite database and session management
- CRUD service layer
- Business-rule and input validation
- Console-based management menus
- Reusable input validation and helper functions
- Many-to-many relationship through association tables
- Dynamic creation and association of Tags and Traits
- Integrity and validation error handling
- Database reset and initialization functionality
- Seed data for development and testing
- Automated service-layer tests using pytest
- FastAPI application and database session dependency
- Pydantic request and response schemas
- REST API endpoints for management of each model
- Interactive API documentation through Swagger UI
- Consistent documentation and docstrings throughout the project

## Database Records
The current backend supports records for:
- Disciplines: Broad categories that separate abilities by their philosophical framework
- Abilities: Character options that grant unique actions and powers
- Tags: Searchable keywords to categorize and sort abilities
- Weapons: Items usable by characters for offensive capabilities
- Armor: Items usable by characters that provide defensive capabilities
- Equipment: General gear that characters can use while adventuring
- Traits: Keywords assigned to weapons and armor to give them additional effects and functionality

The database uses relational associations to connect records where appropriate. For example, Abilities can have multiple Tags, while Weapons and Armor can have multiple Traits.

## Project Structure
```text
rpg-database/
├──api/
│   ├──routers/
│   │  ├──__init__.py
│   │  │  abilities.py
│   │  │  armors.py
│   │  │  disciplines.py
│   │  │  equipments.py
│   │  │  tags.py
│   │  │  traits.py
│   │  └──weapons.py
│   │
│   ├──schemas/
│   │  ├──__init__.py
│   │  │  ability.py
│   │  │  armor.py
│   │  │  discipline.py
│   │  │  equipment.py
│   │  │  tag.py
│   │  │  trait.py
│   │  └──weapon.py
│   │
│   ├──__init__.py
│   │  dependencies.py
│   └──main.py
│
├──helpers/
│   ├──__init__.py
│   │  input_helpers.py
│   │  ability_helpers.py
│   └──item_helpers.py
│
├──menus/
│   ├──__init__.py
│   │  m_abilities.py
│   │  m_armors.py
│   │  m_disciplines.py
│   │  m_equipments.py
│   │  m_tags.py
│   │  m_traits.py
│   │  m_weapons.py
│   └──tools.py
│
├──models/
│   ├──__init__.py
│   │  ability.py
│   │  armor.py
│   │  association_tables.py
│   │  base.py
│   │  discipline.py
│   │  equipment.py
│   │  tag.py
│   │  trait.py
│   └──weapon.py
│
├──seed_data/
│   ├──__init__.py
│   │  seed_abilities.py
│   │  seed_armors.py
│   │  seed_disciplines.py
│   │  seed_equipments.py
│   │  seed_tags.py
│   │  seed_traits.py
│   └──seed_weapons.py
│
├──services/
│   ├──__init__.py
│   │  abilities.py
│   │  armors.py
│   │  disciplines.py
│   │  equipments.py
│   │  tags.py
│   │  traits.py
│   └──weapons.py  
│
├──tests/
│   ├──test_abilities/
│   │  ├──test_create.py
│   │  │  test_retrieve_delete.py
│   │  └── test_update.py
│   │
│   │  __init__.py
│   │  conftest.py
│   │  test_disciplines.py
│   │  test_equipments.py
│   │  test_tags.py
│   │  test_traits.py
│   └──test_weapons.py
│
├──database.py
├──main.py
├──.gitignore
├──README.md
├──reset_db.py
└──seed.py
```
## Architecture
The project is separated into several layers:

### Models
Define the database schema and relationships using SQLAlchemy ORM. Models represent the records stored in the database and establish relationships between them.

### Services
Contain database operations and business logic. CRUD operations, validation, and relationship management are handled here rather than directly by the menus or API routers.

This allows the same business logic to be accessed through multiple interfaces without duplicating validation or database operations.

### API
Provides a REST interface using FastAPI. Routers handle HTTP requests and responses, while Pydantic schemas define the expected request and response data.

The API delegates database operations and business rules to the existing service layer rather than implementing them independently.

FastAPI automatically generates OpenAPI documentation, which is accessible through Swagger UI.

### Menus
Provide the console-based interface for interacting with the database. Menus collect user input and call the appropriate service functions.

### Helpers
Provide reusable input validation and utilities for adding and removing Tags and Traits from records.

### Seed Data
Provides predefined development and testing data without requiring users to manually enter records through the console interface.

### Tests
Provide automated testing for service functions using pytest. Tests use an isolated test database so that test operations do not modify the development database.

## Technologies
- Python: Primary programming language.
- SQLAlchemy: ORM and database interaction.
- SQLite: Relational database.
- FastAPI: REST API framework. 
- Pydantic: Request and response data validation.
- Uvicorn: ASGI server used to run the API.
- Pytest: Automated testing framework.
- OpenAPI/SwaggerUI: API specification and interactive documentation.
- Git/GitHub: Version control and project hosting.

## Installation and Setup
### Requirements
- Python 3.x
- pip

Install the project dependencies:
python -m pip install sqlalchemy fastapi uvicorn pytest

### Initialize the Database
For the initial setup, or to reset the database to its original seeded state:

python reset_db.py

Note: Running this script resets the database and restores the development seed data. Any changes made to the existing database will be lost.

### Run the Console Application
python main.py

The console application provides an interface for creating, viewing, searching, updating, and deleting database records.

### Run the API
From the project root:
python -m uvicorn api.main:app --reload

The --reload option automatically restarts the server when code changes are detected.

## API Documentation
FastAPI generates interactive API documentation through Swagger UI.

When running the API locally, the documentation is available at:

http://127.0.0.1:8000/docs

This interface allows users to inspect available endpoints, view request and response schemas, and execute API requests directly from the browser.

## Testing
Automated testing is being developed using pytest, with a focus on validating service-layer behavior independently of the console interface and API.

Automated testing covers:
- Creating records
- Retrieving individual and multiple records
- Updating individual fields
- Deleting records
- Handling invalid input
- Handling duplicate records
- Enforcing business rules
- Maintaining many-to-many associations
- Removing associations when related records are deleted
- Preventing deletion when required relationships still exist
- Database integrity and error handling

Tests use an isolated database to prevent test operations from affecting development data.

Run the test suite with:
python -m pytest

## Planned Development
Development is being approached incrementally, with the goal of establishing a functional backend and content-browsing interface before implementing more complex character and gameplay systems.

### Phase 1 - Core Backend
- Implement SQLAlchemy models and relational database structure.
- Develop CRUD service functions for all database records.
- Implement business-rule validation for all database records.
- Build console-based management menus.
- Develop automated pytest coverage for service-layer functionality.

### Phase 2 - REST API and Content Access
- Implement intial CRUD API routers for all database models.
- Develop additional endpoints to support frontend browsing and navigation.
- Add search and filtering capabilities, such as:
    - Searching records by name.
    - Retrieving Abilities by Discipline.
    - Filtering Abilities by Tags.
    - Browsing Weapons and Armor by relevant properties.

### Phase 3 - Web Application and Content Browsing
Develop a React frontend that communicates with the FastAPI backend.

Initial functionality will focus on presenting and navigating existing game content:
- Browse Disciplines and their associated Abilities.
- Search and filter game content.
- View detailed Ability descriptions and mechanical properties.
- Browse Weapons, Armor, and Equipment, and any associated Traits.
- Navigate between related records.

The initial objective is to establish a functional, usable interface for exploring the game's content before introducing character management and gameplay mechanics.

### Phase 4 - Character Management and Game Mechanics
Expand the application beyond content browsing to support character creation and progression.

Planned functionality includes:
- Creating and managing character sheets.
- Purchasing Abilities using experience points.
- Purchasing Weapons, Armor, and Equipment using currency.
- Managing character resources and progression.
- Implementing character-specific stats, skills, and other mechanical systems.
- Rolling dice for skills, Abilities, and other tests in the game rules.
- Using Abilities and displaying their results.

### Future Development
A virtual tabletop component may eventually be added, including:
- Combat initiative tracking.
- Turn order management.
- Additional tabletop rules.
- Expanded dice functionality.
- Potential virtual tabletop functionality.

The initial goal is to build a clean, demonstrable application before expanding into more complex tabletop functionality.

## About the Project
This project began as a way to build a practical software portfolio around my own tabletop RPG system while developing experience with relational databases, backend architecture, APIs, and frontend development.

The scope is intentionally being kept manageable during the initial development phase. The first complete version will prioritize demonstrating software development skills and sound application architecture over implementing every nuance of the underlying RPG ruleset.

The current seed data reflects this priority and is intentionally kept simple, allowing development to focus on the underlying database structure, service logic, validation, and API functionality.
