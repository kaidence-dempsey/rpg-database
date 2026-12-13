from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session as DBSession

from api.dependencies import get_db
from api.routers.disciplines import router as disciplines_router
from api.routers.abilities import router as abilities_router
from api.routers.tags import router as tags_router
from api.routers.weapons import router as weapons_router
from api.routers.armors import router as armors_router
from api.routers.equipments import router as equipments_router
from api.routers.traits import router as traits_router


app = FastAPI(
    title= "RPG Database API",
    description= "API for accessing RPG database data.",
    version="1.0.0"
)

@app.get("/")
def root():
    return {"message": "RPG Database API is running."}

app.include_router(disciplines_router)
app.include_router(abilities_router)
app.include_router(tags_router)
app.include_router(weapons_router)
app.include_router(armors_router)
app.include_router(equipments_router)
app.include_router(traits_router)


@app.get("/database-test")
def database_test(db: DBSession = Depends(get_db)):
    return {"database_connected": db is not None}