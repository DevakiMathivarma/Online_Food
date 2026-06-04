from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import FoodItem, Restaurant, User
from app.schema.shema import FoodItemCreate, FoodItemUpdate, FoodItemResponse
from app.auth import get_current_user

router = APIRouter(tags=["Food Items"])


# add food item

@router.post("/food-items", response_model=FoodItemResponse)
def create_food_item(food_item: FoodItemCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    if current_user.role not in ["admin", "manager"]:
        raise HTTPException(
            status_code=403,
            detail="Only admin or manager can add food items"
        )

    if food_item.price <= 0:
        raise HTTPException(
            status_code=400,
            detail="Price must be greater than zero"
        )

    if food_item.available_quantity < 0:
        raise HTTPException(
            status_code=400,
            detail="Quantity cannot be negative"
        )

    restaurant = db.query(Restaurant).filter(
        Restaurant.id == food_item.restaurant_id,
        Restaurant.is_deleted.is_(False)
    ).first()

    if not restaurant:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found"
        )

    existing_food_item = db.query(FoodItem).filter(
        FoodItem.name == food_item.name,
        FoodItem.restaurant_id == food_item.restaurant_id,
        FoodItem.is_deleted.is_(False)
    ).first()

    if existing_food_item:
        raise HTTPException(
            status_code=400,
            detail="Food item already exists in this restaurant"
        )

    new_food_item = FoodItem(
        name=food_item.name,
        description=food_item.description,
        price=food_item.price,
        available_quantity=food_item.available_quantity,
        restaurant_id=food_item.restaurant_id
    )

    db.add(new_food_item)
    db.commit()
    db.refresh(new_food_item)

    return new_food_item


# view food items

@router.get("/food-items", response_model=list[FoodItemResponse])
def view_food_items(skip: int = 0, limit: int = 10, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    food_items = db.query(FoodItem).filter(
        FoodItem.is_deleted.is_(False)
    ).offset(skip).limit(limit).all()

    if food_items:
        return food_items

    raise HTTPException(
        status_code=404,
        detail="No food items found"
    )


# get food item by id

@router.get("/food-items/{food_item_id}", response_model=FoodItemResponse)
def get_food_item(food_item_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    food_item = db.query(FoodItem).filter(
        FoodItem.id == food_item_id,
        FoodItem.is_deleted.is_(False)
    ).first()

    if food_item:
        return food_item

    raise HTTPException(
        status_code=404,
        detail="Food item not found"
    )


# update food item

@router.put("/food-items/{food_item_id}", response_model=FoodItemResponse)
def update_food_item(food_item_id: int, food_item_data: FoodItemUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    if current_user.role not in ["admin", "manager"]:
        raise HTTPException(
            status_code=403,
            detail="Only admin or manager can update food items"
        )

    food_item = db.query(FoodItem).filter(
        FoodItem.id == food_item_id,
        FoodItem.is_deleted.is_(False)
    ).first()

    if not food_item:
        raise HTTPException(
            status_code=404,
            detail="Food item not found"
        )

    if food_item_data.price is not None and food_item_data.price <= 0:
        raise HTTPException(
            status_code=400,
            detail="Price must be greater than zero"
        )

    if food_item_data.available_quantity is not None and food_item_data.available_quantity < 0:
        raise HTTPException(
            status_code=400,
            detail="Quantity cannot be negative"
        )

    update_data = food_item_data.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(food_item, key, value)

    db.commit()
    db.refresh(food_item)

    return food_item


# delete food item

@router.delete("/food-items/{food_item_id}")
def delete_food_item(food_item_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    if current_user.role not in ["admin", "manager"]:
        raise HTTPException(
            status_code=403,
            detail="Only admin or manager can delete food items"
        )

    food_item = db.query(FoodItem).filter(
        FoodItem.id == food_item_id,
        FoodItem.is_deleted.is_(False)
    ).first()

    if not food_item:
        raise HTTPException(
            status_code=404,
            detail="Food item not found"
        )

    food_item.is_deleted = True

    db.commit()

    return {
        "message": "Food item deleted successfully"
    }


# search food item by name

@router.get("/food-items/search")
def search_food_item(name: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    food_items = db.query(FoodItem).filter(
        FoodItem.name.ilike(f"%{name}%"),
        FoodItem.is_deleted.is_(False)
    ).all()

    if food_items:
        return food_items

    raise HTTPException(
        status_code=404,
        detail="No food items found"
    )