# Base Boilerplate API

Boilerplate para APIs FastAPI com SQLAlchemy, Alembic, Pydantic, Docker, pytest e CI/CD.


## Passos para rodar o projeto


### 1. Instalação automática (recomendado para iniciantes)
No terminal, execute:
```bash
chmod +x setup.sh
./setup.sh
```

### 2. Instalação manual (opcional)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install fastapi sqlalchemy alembic pydantic pytest httpx pytest-asyncio uvicorn passlib[bcrypt] python-jose
```
### 3. Execute as migrações do banco
```bash
PYTHONPATH=$(pwd) alembic upgrade head
```

### 2. Execute as migrações do banco
```bash
PYTHONPATH=$(pwd) alembic upgrade head
```

### 4. Rode a aplicação localmente
```bash
make run
```

### 5. Rode os testes
```bash
PYTHONPATH=$(pwd) .venv/bin/pytest tests/
```

### 6. Rode com Docker
```bash
docker-compose up --build
```

### 7. Exemplos de request

---

## Testes automatizados
Os testes cobrem:
- Registro de usuário
- Login
- Acesso protegido (/me)
- Redefinição de senha
- Casos de erro: acesso negado, login errado, registro duplicado, token inválido

Para rodar os testes e ver as mensagens amigáveis:
```bash
PYTHONPATH=$(pwd) .venv/bin/pytest -s tests/
```

---

## Dúvidas comuns
- Se aparecer erro de permissão, rode: `chmod +x setup.sh`
- Se faltar alguma dependência, execute o `setup.sh` novamente.
- Para rodar tudo do zero, basta seguir os passos acima!
```bash
curl http://localhost:8000/
```

### 7. Documentação automática
Acesse [http://localhost:8000/docs](http://localhost:8000/docs)

### 8. Status CI

![CI](https://github.com/kainamf/monorepoapis/actions/workflows/ci.yml/badge.svg)
