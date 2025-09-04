
from fastapi import FastAPI
from app.api import router as api_router

app = FastAPI(title="Base Boilerplate API", version="0.1.0")

app.include_router(api_router)

@app.get("/", tags=["health"])
def health_check():
    return {"msg": "Boilerplate API running!"}
