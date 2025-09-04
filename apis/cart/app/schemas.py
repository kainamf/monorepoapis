from pydantic import BaseModel
from typing import List, Optional

class CouponBase(BaseModel):
    code: str
    discount_percent: float

class CouponCreate(CouponBase):
    pass

class CouponRead(CouponBase):
    id: int
    used: int

class OrderBase(BaseModel):
    cart_id: int
    total: float
    coupon_id: int | None = None
    payment_status: str


class OrderRead(OrderBase):
    id: int



class ProductBase(BaseModel):
    name: str
    price: float
    stock: int

class ProductCreate(ProductBase):
    pass

class ProductRead(ProductBase):
    id: int

class CartItemBase(BaseModel):
    product_id: int
    quantity: int

class CartItemCreate(CartItemBase):
    pass

class CartItemRead(CartItemBase):
    id: int
    product: ProductRead

class CartRead(BaseModel):
    id: int
    user_id: int
    items: List[CartItemRead]
    total: float
