# Monorepo APIs

Este monorepo contém dois projetos principais para portfólio:

## 1. Base Boilerplate API
Boilerplate para APIs FastAPI com SQLAlchemy, Alembic, Pydantic, Docker, pytest e CI/CD.
- Estrutura modular pronta para novos projetos
- Testes automatizados
- Pronto para deploy com Docker

Veja mais em [`apis/base-boilerplate/README.md`](./apis/base-boilerplate/README.md)

## 2. Auth API
API de autenticação completa, pronta para uso e estudo.
- Registro, login, acesso protegido, redefinição e alteração de senha
- JWT, roles, segurança
- Testes automatizados
- Instalação automática via `setup.sh`

Veja mais em [`apis/auth/README.md`](./apis/auth/README.md)

---

## Como usar
1. Escolha o projeto desejado na pasta `apis/`
2. Siga o passo a passo do README de cada projeto
3. Para instalar tudo automaticamente, use o script `setup.sh` (quando disponível)

## Estrutura do monorepo
- `apis/base-boilerplate/` - Boilerplate para APIs
- `apis/auth/` - API de autenticação

---

Dúvidas? Consulte o README de cada projeto ou abra uma issue!
