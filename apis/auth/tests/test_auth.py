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
    user_data = {"name": "Test", "email": "test@example.com", "password": "123456"}
    response = client.post("/register", json=user_data)
    assert response.status_code == 200, f"Falha no registro: {response.text}"
    user = response.json()
    print(f"Usuário criado: {user['name']} | Email: {user['email']} | Senha: {user_data['password']}")
    assert user["email"] == user_data["email"]
    print("Usuário registrado com sucesso!")
    print(f"Testando login com email: {user_data['email']} e senha: {user_data['password']}")
    response = client.post("/login", data={"username": user_data["email"], "password": user_data["password"]})
    assert response.status_code == 200, f"Falha no login: {response.text}"
    token = response.json()["access_token"]
    print(f"Token gerado: {token}")
    assert token
    print("Login realizado com sucesso!")


def test_protected_me():
    print("Testando acesso à rota protegida /me...")
    user_data = {"name": "Test", "email": "me@example.com", "password": "123456"}
    client.post("/register", json=user_data)
    response = client.post("/login", data={"username": user_data["email"], "password": user_data["password"]})
    token = response.json()["access_token"]
    print(f"Token utilizado: {token}")
    response = client.get("/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200, f"Falha no acesso /me: {response.text}"
    user = response.json()
    print(f"Usuário acessado: {user['name']} | Email: {user['email']}")
    assert user["email"] == user_data["email"]
    print("Acesso à rota /me validado com sucesso!")


def test_password_reset():
    print("Testando fluxo de redefinição de senha...")
    user_data = {"name": "Test", "email": "reset@example.com", "password": "oldpass"}
    client.post("/register", json=user_data)
    print(f"Usuário para reset: {user_data['email']} | Senha antiga: {user_data['password']}")
    response = client.post("/password-reset-request", json={"email": user_data["email"]})
    assert response.status_code == 200, f"Falha ao solicitar reset: {response.text}"
    reset_token = response.json()["reset_token"]
    print(f"Token de reset gerado: {reset_token}")
    response = client.post("/password-reset-confirm", json={"token": reset_token, "new_password": "newpass"})
    assert response.status_code == 200, f"Falha ao confirmar reset: {response.text}"
    print(f"Senha redefinida para: newpass")
    response = client.post("/login", data={"username": user_data["email"], "password": "newpass"})
    assert response.status_code == 200, f"Falha no login com nova senha: {response.text}"
    token = response.json()["access_token"]
    print(f"Token após reset: {token}")
    assert token
    print("Redefinição de senha validada com sucesso!")
def test_access_denied_without_token():
    print("Testando acesso negado à rota protegida /me sem token...")
    user_data = {"name": "Test", "email": "negado@example.com", "password": "123456"}
    client.post("/register", json=user_data)
    print(f"Usuário criado: {user_data['email']}")
    response = client.get("/me")
    assert response.status_code == 401, f"Acesso não autorizado deveria retornar 401: {response.text}"
    print("Acesso negado corretamente sem token!")

def test_login_wrong_password():
    print("Testando login com senha errada...")
    user_data = {"name": "Test", "email": "wrongpass@example.com", "password": "123456"}
    client.post("/register", json=user_data)
    print(f"Usuário criado: {user_data['email']} | Senha correta: {user_data['password']} | Senha errada: errada")
    response = client.post("/login", data={"username": user_data["email"], "password": "errada"})
    assert response.status_code == 401, f"Login com senha errada deveria retornar 401: {response.text}"
    print("Login negado corretamente com senha errada!")

def test_register_duplicate_email():
    print("Testando registro com e-mail já existente...")
    user_data1 = {"name": "Test", "email": "duplicado@example.com", "password": "123456"}
    user_data2 = {"name": "Outro", "email": "duplicado@example.com", "password": "654321"}
    client.post("/register", json=user_data1)
    print(f"Primeiro usuário criado: {user_data1['email']} | Senha: {user_data1['password']}")
    response = client.post("/register", json=user_data2)
    print(f"Tentativa de registro duplicado: {user_data2['email']} | Senha: {user_data2['password']}")
    assert response.status_code == 400, f"Registro duplicado deveria retornar 400: {response.text}"
    print("Registro duplicado corretamente bloqueado!")

def test_access_with_invalid_token():
    print("Testando acesso com token inválido...")
    user_data = {"name": "Test", "email": "invalido@example.com", "password": "123456"}
    client.post("/register", json=user_data)
    print(f"Usuário criado: {user_data['email']} | Token inválido usado: token_invalido")
    response = client.get("/me", headers={"Authorization": "Bearer token_invalido"})
    assert response.status_code == 401, f"Token inválido deveria retornar 401: {response.text}"
    print("Acesso negado corretamente com token inválido!")

def test_change_password():
    print("Testando alteração de senha autenticada...")
    user_data = {"name": "Test", "email": "changepass@example.com", "password": "senhaantiga"}
    client.post("/register", json=user_data)
    print(f"Usuário criado: {user_data['email']} | Senha antiga: {user_data['password']}")
    response = client.post("/login", data={"username": user_data["email"], "password": user_data["password"]})
    token = response.json()["access_token"]
    print(f"Token utilizado para alteração: {token}")
    # Tenta alterar senha com senha antiga correta
    response = client.post("/change-password", json={"old_password": user_data["password"], "new_password": "senhanova"}, headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200, f"Falha ao alterar senha: {response.text}"
    print(f"{response.json()['mensagem']} | Nova senha: senhanova")
    # Tenta login com senha antiga (deve falhar)
    response = client.post("/login", data={"username": user_data["email"], "password": user_data["password"]})
    assert response.status_code == 401, "Login com senha antiga deveria falhar!"
    print(f"Tentativa de login com senha antiga ({user_data['password']}): negada!")
    # Tenta login com senha nova (deve funcionar)
    response = client.post("/login", data={"username": user_data["email"], "password": "senhanova"})
    assert response.status_code == 200, "Login com senha nova deveria funcionar!"
    print(f"Login com nova senha (senhanova): sucesso!")
    print("Alteração de senha autenticada validada!")