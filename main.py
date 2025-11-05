from fastapi import FastAPI

from sai.users import router as users_router
from sai.hotel import router as hotel_router
from sai.resto import router as resto_router
from sai.housekeeping import router as housekeeping_router
from sai.inventory import router as inventory_router

app = FastAPI(
    title="Hospitality Management",
    version="1.0.0"
)

app.include_router(users_router, prefix="/users",tags=["users"])
app.include_router(hotel_router, prefix="/hotels", tags=["Hotels"])
app.include_router(resto_router, prefix="/resto", tags=["Restaurant"])
app.include_router(housekeeping_router, prefix="/housekeeping", tags=["Housekeeping"])
app.include_router(inventory_router, prefix="/inventory", tags=["Inventory"])