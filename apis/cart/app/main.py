from fastapi import FastAPI
from .api import router
from .db import Base, engine

app = FastAPI(title="API Carrinho de Compras")

Base.metadata.create_all(bind=engine)

app.include_router(router)
