from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .db import SessionLocal
from . import models, schemas

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
@router.delete("/carts/{cart_id}/items", response_model=schemas.CartRead)
def clear_cart(cart_id: int, db: Session = Depends(get_db)):
    cart = db.query(models.Cart).filter(models.Cart.id == cart_id).first()
    if not cart:
        raise HTTPException(status_code=404, detail="Carrinho não encontrado")
    for item in cart.items:
        product = db.query(models.Product).filter(models.Product.id == item.product_id).first()
        product.stock += item.quantity
        db.delete(item)
    db.commit()
    db.refresh(cart)
    total = 0.0
    items = []
    cart_dict = schemas.CartRead.model_validate({
        "id": cart.id,
        "user_id": cart.user_id,
        "items": items,
        "total": total
    })
    return cart_dict

@router.get("/carts", response_model=list[schemas.CartRead])
def list_carts(db: Session = Depends(get_db)):
    carts = db.query(models.Cart).all()
    result = []
    for cart in carts:
        total = sum(i.quantity * i.product.price for i in cart.items)
        items = [
            schemas.CartItemRead(
                id=i.id,
                product_id=i.product_id,
                quantity=i.quantity,
                product=schemas.ProductRead(
                    id=i.product.id,
                    name=i.product.name,
                    price=i.product.price,
                    stock=i.product.stock
                )
            ) for i in cart.items
        ]
        cart_dict = schemas.CartRead.model_validate({
            "id": cart.id,
            "user_id": cart.user_id,
            "items": items,
            "total": total
        })
        result.append(cart_dict)
    return result
router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# CRUD Cupom
@router.post("/coupons", response_model=schemas.CouponRead)
def create_coupon(coupon: schemas.CouponCreate, db: Session = Depends(get_db)):
    db_coupon = models.Coupon(**coupon.model_dump())
    db.add(db_coupon)
    db.commit()
    db.refresh(db_coupon)
    return db_coupon

@router.get("/coupons", response_model=list[schemas.CouponRead])
def list_coupons(db: Session = Depends(get_db)):
    return db.query(models.Coupon).all()

# Checkout com cupom e pagamento fake
@router.post("/carts/{cart_id}/checkout", response_model=schemas.OrderRead)
def checkout(cart_id: int, coupon_code: str = None, db: Session = Depends(get_db)):
    cart = db.query(models.Cart).filter(models.Cart.id == cart_id).first()
    if not cart or not cart.items:
        raise HTTPException(status_code=400, detail="Carrinho vazio ou não encontrado")
    total = sum(item.quantity * item.product.price for item in cart.items)
    coupon = None
    if coupon_code:
        coupon = db.query(models.Coupon).filter(models.Coupon.code == coupon_code).first()
        if coupon:
            total = total * (1 - coupon.discount_percent / 100)
            coupon.used += 1
            db.commit()
    # Integração fake com gateway
    payment_status = "paid"  # Simula pagamento aprovado
    order = models.Order(cart_id=cart_id, total=total, coupon_id=coupon.id if coupon else None, payment_status=payment_status)
    db.add(order)
    db.commit()
    db.refresh(order)
    return schemas.OrderRead.model_validate(order.__dict__)

# Relatório de produtos vendidos
@router.get("/report/products-sold")
def report_products_sold(db: Session = Depends(get_db)):
    # Soma total vendido por produto
    from sqlalchemy import func
    result = db.query(models.Product.name, func.sum(models.CartItem.quantity).label("sold")).join(models.CartItem).group_by(models.Product.id).all()
    return [{"product": r[0], "sold": r[1] or 0} for r in result]


from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .db import SessionLocal
from . import models, schemas

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.delete("/carts/{cart_id}/items", response_model=schemas.CartRead)
def clear_cart(cart_id: int, db: Session = Depends(get_db)):
    cart = db.query(models.Cart).filter(models.Cart.id == cart_id).first()
    if not cart:
        raise HTTPException(status_code=404, detail="Carrinho não encontrado")
    for item in cart.items:
        product = db.query(models.Product).filter(models.Product.id == item.product_id).first()
        product.stock += item.quantity
        db.delete(item)
    db.commit()
    db.refresh(cart)
    total = 0.0
    items = []
    cart_dict = schemas.CartRead.model_validate({
        "id": cart.id,
        "user_id": cart.user_id,
        "items": items,
        "total": total
    })
    return cart_dict

@router.get("/carts", response_model=list[schemas.CartRead])
def list_carts(db: Session = Depends(get_db)):
    carts = db.query(models.Cart).all()
    result = []
    for cart in carts:
        total = sum(i.quantity * i.product.price for i in cart.items)
        items = [
            schemas.CartItemRead(
                id=i.id,
                product_id=i.product_id,
                quantity=i.quantity,
                product=schemas.ProductRead(
                    id=i.product.id,
                    name=i.product.name,
                    price=i.product.price,
                    stock=i.product.stock
                )
            ) for i in cart.items
        ]
        cart_dict = schemas.CartRead.model_validate({
            "id": cart.id,
            "user_id": cart.user_id,
            "items": items,
            "total": total
        })
        result.append(cart_dict)
    return result

# CRUD Produto
@router.post("/products", response_model=schemas.ProductRead)
def create_product(product: schemas.ProductCreate, db: Session = Depends(get_db)):
    db_product = models.Product(**product.model_dump())
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product

@router.get("/products", response_model=list[schemas.ProductRead])
def list_products(db: Session = Depends(get_db)):
    return db.query(models.Product).all()

@router.get("/products/{product_id}", response_model=schemas.ProductRead)
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(models.Product).filter(models.Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    return product

@router.put("/products/{product_id}", response_model=schemas.ProductRead)
def update_product(product_id: int, product: schemas.ProductCreate, db: Session = Depends(get_db)):
    db_product = db.query(models.Product).filter(models.Product.id == product_id).first()
    if not db_product:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    for key, value in product.model_dump().items():
        setattr(db_product, key, value)
    db.commit()
    db.refresh(db_product)
    return db_product

@router.delete("/products/{product_id}")
def delete_product(product_id: int, db: Session = Depends(get_db)):
    db_product = db.query(models.Product).filter(models.Product.id == product_id).first()
    if not db_product:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    db.delete(db_product)
    db.commit()
    return {"mensagem": "Produto removido com sucesso"}

# CRUD Carrinho
@router.post("/carts", response_model=schemas.CartRead)
def create_cart(user_id: int, db: Session = Depends(get_db)):
    cart = models.Cart(user_id=user_id)
    db.add(cart)
    db.commit()
    db.refresh(cart)
    cart_dict = schemas.CartRead.model_validate({
        "id": cart.id,
        "user_id": cart.user_id,
        "items": cart.items,
        "total": 0.0
    })
    return cart_dict

@router.get("/carts/{cart_id}", response_model=schemas.CartRead)
def get_cart(cart_id: int, db: Session = Depends(get_db)):
    cart = db.query(models.Cart).filter(models.Cart.id == cart_id).first()
    if not cart:
        raise HTTPException(status_code=404, detail="Carrinho não encontrado")
    # Calcular total
    total = sum(item.quantity * item.product.price for item in cart.items)
    cart_dict = schemas.CartRead.model_validate({
        "id": cart.id,
        "user_id": cart.user_id,
        "items": cart.items,
        "total": total
    })
    return cart_dict

@router.post("/carts/{cart_id}/items", response_model=schemas.CartRead)
def add_item(cart_id: int, item: schemas.CartItemCreate, db: Session = Depends(get_db)):
    cart = db.query(models.Cart).filter(models.Cart.id == cart_id).first()
    if not cart:
        raise HTTPException(status_code=404, detail="Carrinho não encontrado")
    product = db.query(models.Product).filter(models.Product.id == item.product_id).first()
    if not product or product.stock < item.quantity:
        raise HTTPException(status_code=400, detail="Produto não disponível ou estoque insuficiente")
    cart_item = models.CartItem(cart_id=cart_id, product_id=item.product_id, quantity=item.quantity)
    db.add(cart_item)
    product.stock -= item.quantity
    db.commit()
    db.refresh(cart)
    # Calcular total
    total = sum(i.quantity * i.product.price for i in cart.items)
    items = [
        schemas.CartItemRead(
            id=i.id,
            product_id=i.product_id,
            quantity=i.quantity,
            product=schemas.ProductRead(
                id=i.product.id,
                name=i.product.name,
                price=i.product.price,
                stock=i.product.stock
            )
        ) for i in cart.items
    ]
    cart_dict = schemas.CartRead.model_validate({
        "id": cart.id,
        "user_id": cart.user_id,
        "items": items,
        "total": total
    })
    return cart_dict

@router.put("/carts/{cart_id}/items/{item_id}", response_model=schemas.CartRead)
def update_item(cart_id: int, item_id: int, item: schemas.CartItemCreate, db: Session = Depends(get_db)):
    cart_item = db.query(models.CartItem).filter(models.CartItem.id == item_id, models.CartItem.cart_id == cart_id).first()
    if not cart_item:
        raise HTTPException(status_code=404, detail="Item não encontrado no carrinho")
    product = db.query(models.Product).filter(models.Product.id == item.product_id).first()
    if not product or product.stock + cart_item.quantity < item.quantity:
        raise HTTPException(status_code=400, detail="Produto não disponível ou estoque insuficiente")
    # Atualiza estoque
    product.stock += cart_item.quantity - item.quantity
    cart_item.quantity = item.quantity
    db.commit()
    cart = db.query(models.Cart).filter(models.Cart.id == cart_id).first()
    total = sum(i.quantity * i.product.price for i in cart.items)
    items = [
        schemas.CartItemRead(
            id=i.id,
            product_id=i.product_id,
            quantity=i.quantity,
            product=schemas.ProductRead(
                id=i.product.id,
                name=i.product.name,
                price=i.product.price,
                stock=i.product.stock
            )
        ) for i in cart.items
    ]
    cart_dict = schemas.CartRead.model_validate({
        "id": cart.id,
        "user_id": cart.user_id,
        "items": items,
        "total": total
    })
    return cart_dict

@router.delete("/carts/{cart_id}/items/{item_id}", response_model=schemas.CartRead)
def remove_item(cart_id: int, item_id: int, db: Session = Depends(get_db)):
    cart_item = db.query(models.CartItem).filter(models.CartItem.id == item_id, models.CartItem.cart_id == cart_id).first()
    if not cart_item:
        raise HTTPException(status_code=404, detail="Item não encontrado no carrinho")
    product = db.query(models.Product).filter(models.Product.id == cart_item.product_id).first()
    product.stock += cart_item.quantity
    db.delete(cart_item)
    db.commit()
    cart = db.query(models.Cart).filter(models.Cart.id == cart_id).first()
    total = sum(i.quantity * i.product.price for i in cart.items)
    cart_dict = schemas.CartRead.model_validate({
        "id": cart.id,
        "user_id": cart.user_id,
        "items": cart.items,
        "total": total
    })
    return cart_dict

# Checkout simples
@router.post("/carts/{cart_id}/checkout")
def checkout(cart_id: int, db: Session = Depends(get_db)):
    cart = db.query(models.Cart).filter(models.Cart.id == cart_id).first()
    if not cart or not cart.items:
        raise HTTPException(status_code=400, detail="Carrinho vazio ou não encontrado")
    total = sum(item.quantity * item.product.price for item in cart.items)
    # Aqui seria feita integração com gateway de pagamento
    # Para exemplo, apenas retorna sucesso
    return {"mensagem": "Pedido finalizado com sucesso!", "total": total}
