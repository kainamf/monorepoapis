# API Carrinho de Compras

API completa para carrinho de compras, com modelagem relacional e lógica de negócios.

## Funcionalidades
- CRUD de produtos (nome, preço, estoque)
- CRUD de carrinho por usuário (adicionar/remover itens, atualizar quantidade)
- Cálculo automático do total do carrinho
- Finalização do pedido (checkout simples)
- Extras: cupons de desconto, integração fake com gateway de pagamento, relatório de produtos vendidos

## Instalação
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install fastapi sqlalchemy pydantic uvicorn
```

## Como rodar
```bash
uvicorn app.main:app --reload
```

## Testes automatizados
```bash
pytest -s tests/
```

## Estrutura
- `app/models.py`: Modelos SQLAlchemy
- `app/schemas.py`: Schemas Pydantic
- `app/api.py`: Rotas e lógica de negócios
- `app/main.py`: Inicialização FastAPI
- `app/db.py`: Configuração do banco
- `tests/`: Testes automatizados

## Exemplos de uso
- Criar produto: `POST /products`
- Listar produtos: `GET /products`
- Criar carrinho: `POST /carts?user_id=1`
- Adicionar item: `POST /carts/{cart_id}/items`
- Atualizar item: `PUT /carts/{cart_id}/items/{item_id}`
- Remover item: `DELETE /carts/{cart_id}/items/{item_id}`
- Limpar carrinho: `DELETE /carts/{cart_id}/items`
- Checkout: `POST /carts/{cart_id}/checkout`
- Listar carrinhos: `GET /carts`

---

## Observações
- O banco usado é SQLite local (`cart.db`)
- O projeto é modular e pronto para expansão (cupons, relatórios, integração com pagamentos)

## Novas funcionalidades
- Limpar todos os itens do carrinho com um único endpoint
- Listar todos os carrinhos existentes
- Testes automatizados para as novas rotas
