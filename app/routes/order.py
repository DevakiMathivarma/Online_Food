from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Order, OrderItem, Customer, FoodItem, Restaurant, User
from app.schema.shema import OrderCreate, OrderResponse, OrderStatusUpdate
from app.auth import get_current_user

router = APIRouter(tags=["Orders"])


# place order

@router.post("/orders", response_model=OrderResponse)
def place_order(order: OrderCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    customer = db.query(Customer).filter(
        Customer.id == order.customer_id,
        Customer.is_deleted.is_(False)
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    restaurant = db.query(Restaurant).filter(
        Restaurant.id == order.restaurant_id,
        Restaurant.is_deleted.is_(False)
    ).first()

    if not restaurant:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found"
        )

    if not order.items:
        raise HTTPException(
            status_code=400,
            detail="Order must contain at least one food item"
        )

    new_order = Order(
        customer_id=order.customer_id,
        restaurant_id=order.restaurant_id,
        status="Pending",
        total_amount=0
    )

    db.add(new_order)
    db.flush()

    total_amount = 0

    for item in order.items:

        food_item = db.query(FoodItem).filter(
            FoodItem.id == item.food_item_id,
            FoodItem.is_deleted.is_(False)
        ).first()

        if not food_item:
            raise HTTPException(
                status_code=404,
                detail=f"Food item {item.food_item_id} not found"
            )

        if food_item.restaurant_id != order.restaurant_id:
            raise HTTPException(
                status_code=400,
                detail=f"{food_item.name} does not belong to selected restaurant"
            )

        if item.quantity <= 0:
            raise HTTPException(
                status_code=400,
                detail="Quantity must be greater than zero"
            )

        if food_item.available_quantity < item.quantity:
            raise HTTPException(
                status_code=400,
                detail=f"Insufficient stock for {food_item.name}"
            )

        subtotal = food_item.price * item.quantity

        order_item = OrderItem(
            order_id=new_order.id,
            food_item_id=item.food_item_id,
            quantity=item.quantity,
            price=food_item.price,
            subtotal=subtotal
        )

        db.add(order_item)

        food_item.available_quantity -= item.quantity

        total_amount += subtotal

    new_order.total_amount = total_amount

    db.commit()
    db.refresh(new_order)

    return new_order


# view orders

@router.get("/orders", response_model=list[OrderResponse])
def view_orders(skip: int = 0, limit: int = 10, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    orders = db.query(Order).offset(skip).limit(limit).all()

    if orders:
        return orders

    raise HTTPException(
        status_code=404,
        detail="No orders found"
    )


# get order by id

@router.get("/orders/{order_id}", response_model=OrderResponse)
def get_order(order_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    order = db.query(Order).filter(
        Order.id == order_id
    ).first()

    if order:
        return order

    raise HTTPException(
        status_code=404,
        detail="Order not found"
    )


# update order status

@router.put("/orders/{order_id}/status", response_model=OrderResponse)
def update_order_status(order_id: int, status_data: OrderStatusUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    order = db.query(Order).filter(
        Order.id == order_id
    ).first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    if order.status == "Cancelled":
        raise HTTPException(
            status_code=400,
            detail="Cancelled orders cannot be modified"
        )

    order.status = status_data.status

    db.commit()
    db.refresh(order)

    return order


# cancel order

@router.put("/orders/{order_id}/cancel")
def cancel_order(order_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    order = db.query(Order).filter(
        Order.id == order_id
    ).first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    if order.status == "Cancelled":
        raise HTTPException(
            status_code=400,
            detail="Order already cancelled"
        )

    for item in order.order_items:

        food_item = db.query(FoodItem).filter(
            FoodItem.id == item.food_item_id
        ).first()

        if food_item:
            food_item.available_quantity += item.quantity

    order.status = "Cancelled"

    db.commit()

    return {
        "message": "Order cancelled successfully"
    }


# search orders by status

@router.get("/orders/search")
def search_orders(status: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    orders = db.query(Order).filter(
        Order.status.ilike(f"%{status}%")
    ).all()

    if orders:
        return orders

    raise HTTPException(
        status_code=404,
        detail="No orders found"
    )