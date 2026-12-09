from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.database import engine, Base
from app import models  
from app.routers import products

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(title="Product Inventory API", lifespan=lifespan)
app.include_router(products.router)
