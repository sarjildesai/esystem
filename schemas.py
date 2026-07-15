from pydantic import BaseModel, Field
from typing import Optional


class RegisterUser(BaseModel):
    username: str = Field(..., min_length=3, max_length=30)
    password: str = Field(..., min_length=8)
    role: str = "customer"


class LoginUser(BaseModel):
    username: str
    password: str


class Product(BaseModel):
    id: int
    name: str = Field(..., min_length=2)
    price: float = Field(..., gt=0)
    stock: int = Field(..., ge=0)


class AddProduct(BaseModel):
    name: str = Field(..., min_length=2)
    price: float = Field(..., gt=0)
    stock: int = Field(..., ge=0)


class UpdateProduct(BaseModel):
    id: int
    name: Optional[str] = Field(default=None, min_length=2)
    price: Optional[float] = Field(default=None, gt=0)

    stock: Optional[int] = Field(default=None, ge=0)

class CartItem(BaseModel):
    id: int
    name: str
    price: float
    quantity: int

class WishlistItem(BaseModel):
    id: int
    name: str
    price: float

class Checkout(BaseModel):
    pass