import pytest
from fastapi.testclient import TestClient


from app.main import app
from app import models
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.db import Base
from app.api import get_db

DATABASE_URL = "sqlite:///./test_auth.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)

# Sobrescreve a dependência do banco para usar o banco de testes
def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

@pytest.fixture(autouse=True)
def setup_and_teardown():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


def test_register_and_login():
    print("Testando registro de usuário...")
    response = client.post("/register", json={"name": "Test", "email": "test@example.com", "password": "123456"})
    assert response.status_code == 200, f"Falha no registro: {response.text}"
    user = response.json()
    assert user["email"] == "test@example.com"
    print("Usuário registrado com sucesso!")
    print("Testando login...")
    response = client.post("/login", data={"username": "test@example.com", "password": "123456"})
    assert response.status_code == 200, f"Falha no login: {response.text}"
    token = response.json()["access_token"]
    assert token
    print("Login realizado com sucesso! Token gerado.")


def test_protected_me():
    print("Testando acesso à rota protegida /me...")
    client.post("/register", json={"name": "Test", "email": "me@example.com", "password": "123456"})
    response = client.post("/login", data={"username": "me@example.com", "password": "123456"})
    token = response.json()["access_token"]
    response = client.get("/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200, f"Falha no acesso /me: {response.text}"
    user = response.json()
    assert user["email"] == "me@example.com"
    print("Acesso à rota /me validado com sucesso!")


def test_password_reset():
    print("Testando fluxo de redefinição de senha...")
    client.post("/register", json={"name": "Test", "email": "reset@example.com", "password": "oldpass"})
    response = client.post("/password-reset-request", json={"email": "reset@example.com"})
    assert response.status_code == 200, f"Falha ao solicitar reset: {response.text}"
    reset_token = response.json()["reset_token"]
    response = client.post("/password-reset-confirm", json={"token": reset_token, "new_password": "newpass"})
    assert response.status_code == 200, f"Falha ao confirmar reset: {response.text}"
    response = client.post("/login", data={"username": "reset@example.com", "password": "newpass"})
    assert response.status_code == 200, f"Falha no login com nova senha: {response.text}"
    token = response.json()["access_token"]
    assert token
    print("Redefinição de senha validada com sucesso!")
def test_access_denied_without_token():
    print("Testando acesso negado à rota protegida /me sem token...")
    client.post("/register", json={"name": "Test", "email": "negado@example.com", "password": "123456"})
    response = client.get("/me")
    assert response.status_code == 401, f"Acesso não autorizado deveria retornar 401: {response.text}"
    print("Acesso negado corretamente sem token!")

def test_login_wrong_password():
    print("Testando login com senha errada...")
    client.post("/register", json={"name": "Test", "email": "wrongpass@example.com", "password": "123456"})
    response = client.post("/login", data={"username": "wrongpass@example.com", "password": "errada"})
    assert response.status_code == 401, f"Login com senha errada deveria retornar 401: {response.text}"
    print("Login negado corretamente com senha errada!")

def test_register_duplicate_email():
    print("Testando registro com e-mail já existente...")
    client.post("/register", json={"name": "Test", "email": "duplicado@example.com", "password": "123456"})
    response = client.post("/register", json={"name": "Outro", "email": "duplicado@example.com", "password": "654321"})
    assert response.status_code == 400, f"Registro duplicado deveria retornar 400: {response.text}"
    print("Registro duplicado corretamente bloqueado!")

def test_access_with_invalid_token():
    print("Testando acesso com token inválido...")
    client.post("/register", json={"name": "Test", "email": "invalido@example.com", "password": "123456"})
    response = client.get("/me", headers={"Authorization": "Bearer token_invalido"})
    assert response.status_code == 401, f"Token inválido deveria retornar 401: {response.text}"
    print("Acesso negado corretamente com token inválido!")

def test_change_password():
    print("Testando alteração de senha autenticada...")
    client.post("/register", json={"name": "Test", "email": "changepass@example.com", "password": "senhaantiga"})
    response = client.post("/login", data={"username": "changepass@example.com", "password": "senhaantiga"})
    token = response.json()["access_token"]
    # Tenta alterar senha com senha antiga correta
    response = client.post("/change-password", json={"old_password": "senhaantiga", "new_password": "senhanova"}, headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200, f"Falha ao alterar senha: {response.text}"
    print(response.json()["mensagem"])
    # Tenta login com senha antiga (deve falhar)
    response = client.post("/login", data={"username": "changepass@example.com", "password": "senhaantiga"})
    assert response.status_code == 401, "Login com senha antiga deveria falhar!"
    # Tenta login com senha nova (deve funcionar)
    response = client.post("/login", data={"username": "changepass@example.com", "password": "senhanova"})
    assert response.status_code == 200, "Login com senha nova deveria funcionar!"
    print("Alteração de senha autenticada validada!")