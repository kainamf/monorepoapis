import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.db import Base, engine, SessionLocal

client = TestClient(app)

@pytest.fixture(autouse=True)
def setup_and_teardown():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

def test_crud_product():
    print("Testando CRUD de produtos...")
    # Criar produto
    prod = {"name": "Notebook", "price": 3500.0, "stock": 10}
    r = client.post("/products", json=prod)
    assert r.status_code == 200
    prod_id = r.json()["id"]
    print(f"Produto criado: {r.json()}")
    # Listar produtos
    r = client.get("/products")
    assert r.status_code == 200
    print(f"Produtos listados: {r.json()}")
    # Atualizar produto
    r = client.put(f"/products/{prod_id}", json={"name": "Notebook Gamer", "price": 4000.0, "stock": 8})
    assert r.status_code == 200
    print(f"Produto atualizado: {r.json()}")
    # Remover produto
    r = client.delete(f"/products/{prod_id}")
    assert r.status_code == 200
    print(f"Produto removido: {r.json()}")

def test_cart_flow():
    print("Testando fluxo de carrinho...")
    # Criar produto
    prod = {"name": "Mouse", "price": 150.0, "stock": 5}
    r = client.post("/products", json=prod)
    prod_id = r.json()["id"]
    # Criar carrinho
    r = client.post("/carts", params={"user_id": 1})
    cart_id = r.json()["id"]
    print(f"Carrinho criado: {r.json()}")
    # Adicionar item
    r = client.post(f"/carts/{cart_id}/items", json={"product_id": prod_id, "quantity": 2})
    assert r.status_code == 200
    print(f"Item adicionado ao carrinho: {r.json()}")
    # Atualizar quantidade
    item_id = r.json()["items"][0]["id"]
    r = client.put(f"/carts/{cart_id}/items/{item_id}", json={"product_id": prod_id, "quantity": 3})
    assert r.status_code == 200
    print(f"Item atualizado: {r.json()}")
    # Checkout (com item no carrinho)
    r = client.post(f"/carts/{cart_id}/checkout")
    assert r.status_code == 200
    print(f"Checkout realizado: {r.json()}")
    # Remover item
    r = client.delete(f"/carts/{cart_id}/items/{item_id}")
    assert r.status_code == 200
    print(f"Item removido: {r.json()}")

def test_clear_cart():
    print("Testando limpar carrinho...")
    # Criar produto
    prod = {"name": "Teclado", "price": 200.0, "stock": 10}
    r = client.post("/products", json=prod)
    prod_id = r.json()["id"]
    # Criar carrinho
    r = client.post("/carts", params={"user_id": 2})
    cart_id = r.json()["id"]
    # Adicionar item
    r = client.post(f"/carts/{cart_id}/items", json={"product_id": prod_id, "quantity": 5})
    assert r.status_code == 200
    # Limpar carrinho
    r = client.delete(f"/carts/{cart_id}/items")
    assert r.status_code == 200
    assert r.json()["items"] == []
    assert r.json()["total"] == 0.0
    print(f"Carrinho limpo: {r.json()}")

def test_list_carts():
    print("Testando listar carrinhos...")
    # Criar dois carrinhos
    r1 = client.post("/carts", params={"user_id": 10})
    r2 = client.post("/carts", params={"user_id": 20})
    # Listar carrinhos
    r = client.get("/carts")
    assert r.status_code == 200
    carts = r.json()
    assert len(carts) >= 2
    print(f"Carrinhos listados: {carts}")
