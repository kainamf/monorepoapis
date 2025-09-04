# Base Boilerplate API

Boilerplate para APIs FastAPI com SQLAlchemy, Alembic, Pydantic, Docker, pytest e CI/CD.


## Passos para rodar o projeto

### 1. Instale as dependências
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install fastapi sqlalchemy alembic pydantic pytest httpx pytest-asyncio uvicorn
```

### 2. Execute as migrações do banco
```bash
PYTHONPATH=$(pwd) alembic upgrade head
```

### 3. Rode a aplicação localmente
```bash
make run
```

### 4. Rode os testes
```bash
PYTHONPATH=$(pwd) .venv/bin/pytest tests/
```

### 5. Rode com Docker
```bash
docker-compose up --build
```

### 6. Exemplos de request
```bash
curl http://localhost:8000/
```

### 7. Documentação automática
Acesse [http://localhost:8000/docs](http://localhost:8000/docs)

### 8. Status CI

![CI](https://github.com/kainamf/monorepoapis/actions/workflows/ci.yml/badge.svg)
