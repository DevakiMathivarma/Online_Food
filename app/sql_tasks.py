from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, desc

from app.db import get_db
from app.models import Order, OrderItem, FoodItem, Customer, Restaurant, User
from app.auth import admin_required

router = APIRouter(tags=["Reports"])

@router.get("/reports/top-selling-food-items")
def top_selling_food_items(db: Session = Depends(get_db), current_user: User = Depends(admin_required)):

    result = db.query(
        FoodItem.name,
        func.sum(OrderItem.quantity).label("total_sold")
    ).join(
        OrderItem,
        FoodItem.id == OrderItem.food_item_id
    ).group_by(
        FoodItem.id,
        FoodItem.name
    ).order_by(
        desc("total_sold")
    ).all()

    if not result:
        raise HTTPException(
            status_code=404,
            detail="No sales data found"
        )

    return result

@router.get("/reports/total-revenue")
def total_revenue(db: Session = Depends(get_db), current_user: User = Depends(admin_required)):

    revenue = db.query(
        func.sum(Order.total_amount)
    ).filter(
        Order.status != "Cancelled"
    ).scalar()

    return {
        "total_revenue": revenue or 0
    }

@router.get("/reports/top-customers")
def customers_with_more_than_three_orders(db: Session = Depends(get_db), current_user: User = Depends(admin_required)):

    result = db.query(
        Customer.name,
        Customer.email,
        func.count(Order.id).label("total_orders")
    ).join(
        Order,
        Customer.id == Order.customer_id
    ).group_by(
        Customer.id,
        Customer.name,
        Customer.email
    ).having(
        func.count(Order.id) > 3
    ).all()

    if not result:
        raise HTTPException(
            status_code=404,
            detail="No customers found"
        )

    return result

@router.get("/reports/most-popular-restaurant")
def most_popular_restaurant(db: Session = Depends(get_db), current_user: User = Depends(admin_required)):

    result = db.query(
        Restaurant.name,
        func.count(Order.id).label("total_orders")
    ).join(
        Order,
        Restaurant.id == Order.restaurant_id
    ).group_by(
        Restaurant.id,
        Restaurant.name
    ).order_by(
        desc("total_orders")
    ).first()

    if not result:
        raise HTTPException(
            status_code=404,
            detail="No restaurant data found"
        )

    return {
        "restaurant_name": result.name,
        "total_orders": result.total_orders
    }

@router.get("/reports/daily-order-report")
def daily_order_report(db: Session = Depends(get_db), current_user: User = Depends(admin_required)):

    result = db.query(
        func.date(Order.created_at).label("order_date"),
        func.count(Order.id).label("total_orders"),
        func.sum(Order.total_amount).label("total_revenue")
    ).group_by(
        func.date(Order.created_at)
    ).order_by(
        func.date(Order.created_at)
    ).all()

    if not result:
        raise HTTPException(
            status_code=404,
            detail="No report data found"
        )

    return result

@router.get("/reports/food-item-ranking")
def food_item_ranking(db: Session = Depends(get_db), current_user: User = Depends(admin_required)):

    result = db.query(
        FoodItem.name,
        func.sum(OrderItem.quantity).label("total_sold"),
        func.rank().over(
            order_by=func.sum(OrderItem.quantity).desc()
        ).label("rank")
    ).join(
        OrderItem,
        FoodItem.id == OrderItem.food_item_id
    ).group_by(
        FoodItem.id,
        FoodItem.name
    ).all()

    if not result:
        raise HTTPException(
            status_code=404,
            detail="No ranking data found"
        )

    return result