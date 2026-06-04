from pydantic import BaseModel, ConfigDict
from datetime import datetime


# USER SCHEMAS

class UserBase(BaseModel):
    username: str
    email: str

class UserCreate(UserBase):
    password: str
    role: str = "customer"

class UserLogin(BaseModel):
    email: str
    password: str

class UserUpdate(BaseModel):
    username: str | None = None
    email: str | None = None
    role: str | None = None

class UserResponse(UserBase):
    id: int
    role: str
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    access_token: str
    token_type: str


# RESTAURANT SCHEMAS

class RestaurantBase(BaseModel):
    name: str
    address: str
    phone: str
    cuisine_type: str

class RestaurantCreate(RestaurantBase):
    manager_id: int

class RestaurantUpdate(BaseModel):
    name: str | None = None
    address: str | None = None
    phone: str | None = None
    cuisine_type: str | None = None
    manager_id: int | None = None

class RestaurantResponse(RestaurantBase):
    id: int
    manager_id: int | None
    is_deleted: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# FOOD ITEM SCHEMAS

class FoodItemBase(BaseModel):
    name: str
    description: str
    price: float
    available_quantity: int

class FoodItemCreate(FoodItemBase):
    restaurant_id: int

class FoodItemUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    price: float | None = None
    available_quantity: int | None = None

class FoodItemResponse(FoodItemBase):
    id: int
    restaurant_id: int
    is_deleted: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# CUSTOMER SCHEMAS

class CustomerBase(BaseModel):
    name: str
    email: str
    phone: str
    address: str

class CustomerCreate(CustomerBase):
    pass

class CustomerUpdate(BaseModel):
    name: str | None = None
    email: str | None = None
    phone: str | None = None
    address: str | None = None

class CustomerResponse(CustomerBase):
    id: int
    is_deleted: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ORDER ITEM SCHEMAS

class OrderItemBase(BaseModel):
    food_item_id: int
    quantity: int

class OrderItemCreate(OrderItemBase):
    pass

class OrderItemResponse(OrderItemBase):
    id: int
    price: float
    subtotal: float

    model_config = ConfigDict(from_attributes=True)


# ORDER SCHEMAS

class OrderBase(BaseModel):
    customer_id: int
    restaurant_id: int

class OrderCreate(OrderBase):
    items: list[OrderItemCreate]

class OrderStatusUpdate(BaseModel):
    status: str

class OrderResponse(OrderBase):
    id: int
    status: str
    total_amount: float
    created_at: datetime
    order_items: list[OrderItemResponse]

    model_config = ConfigDict(from_attributes=True)