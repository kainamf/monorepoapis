# Auth API

API de autenticação completa para portfólio, construída com FastAPI, SQLAlchemy, Alembic, Pydantic, Docker e pytest.

## Funcionalidades
- Registro de usuário
- Login (JWT)
- Acesso protegido (/me)
- Redefinição de senha
- Alteração de senha autenticada
- Casos de erro: acesso negado, login errado, registro duplicado, token inválido
- Testes automatizados

## Instalação automática (recomendado)
```bash
chmod +x setup.sh
./setup.sh
```

## Instalação manual
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install fastapi sqlalchemy alembic pydantic pytest httpx pytest-asyncio uvicorn passlib[bcrypt] python-jose
PYTHONPATH=$(pwd) alembic upgrade head
```

## Rodando a aplicação
```bash
make run
```

## Rodando os testes
```bash
PYTHONPATH=$(pwd) .venv/bin/pytest -s tests/
```

## Rodando com Docker
```bash
docker-compose up --build
```

## Estrutura
- `app/` - Código principal da API
- `tests/` - Testes automatizados
- `setup.sh` - Instalação automática

## Exemplos de uso
- Registro: `POST /register`
- Login: `POST /login`
- Acesso protegido: `GET /me` (com Bearer Token)
- Redefinição de senha: `POST /password-reset-request` e `POST /password-reset-confirm`
- Alteração de senha: `POST /change-password` (autenticado)

---

## Dúvidas comuns
- Se aparecer erro de permissão, rode: `chmod +x setup.sh`
- Se faltar alguma dependência, execute o `setup.sh` novamente.
- Para rodar tudo do zero, basta seguir os passos acima!
