from fastapi import APIRouter

router = APIRouter()

# Exemplo de rota modular
@router.get("/hello", tags=["example"])
def hello():
    return {"msg": "Hello from API router!"}
