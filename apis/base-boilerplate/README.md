# Base Boilerplate API

Boilerplate para APIs FastAPI com SQLAlchemy, Alembic, Pydantic, Docker, pytest e CI/CD.

## Como rodar localmente

```bash
make run
```

## Como rodar os testes

```bash
make test
```

## Como rodar com Docker

```bash
docker-compose up --build
```

## Como aplicar migrações

```bash
make migrate
```

## Exemplos de request

```bash
curl http://localhost:8000/
```

## Documentação automática

Acesse [http://localhost:8000/docs](http://localhost:8000/docs)

## Status CI

![CI](https://github.com/kainamf/monorepoapis/actions/workflows/ci.yml/badge.svg)
