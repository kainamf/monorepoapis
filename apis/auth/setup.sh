#!/bin/bash
# Script de instalação automática para ambiente Python FastAPI
set -e

# Cria e ativa o ambiente virtual
python3 -m venv .venv
source .venv/bin/activate

# Atualiza pip e instala dependências
pip install --upgrade pip
pip install fastapi sqlalchemy alembic pydantic pytest httpx pytest-asyncio uvicorn passlib[bcrypt] python-jose

# Executa migrações do banco
PYTHONPATH=$(pwd) alembic upgrade head

echo "Ambiente pronto! Para rodar a API: make run"
echo "Para rodar os testes: PYTHONPATH=$(pwd) .venv/bin/pytest -s tests/"
