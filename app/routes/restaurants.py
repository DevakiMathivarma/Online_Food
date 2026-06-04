from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Restaurant, User
from app.schema.shema import RestaurantCreate, RestaurantUpdate, RestaurantResponse
from app.auth import get_current_user

router = APIRouter(tags=["Restaurants"])


# add restaurant

@router.post("/restaurants", response_model=RestaurantResponse)
def create_restaurant(restaurant: RestaurantCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    if current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Only admin can add restaurants"
        )

    existing_restaurant = db.query(Restaurant).filter(Restaurant.name == restaurant.name, Restaurant.address == restaurant.address, Restaurant.is_deleted == False).first()

    if existing_restaurant:
        raise HTTPException(
            status_code=400,
            detail="Restaurant already exists"
        )

    manager = db.query(User).filter(User.id == restaurant.manager_id).first()

    if not manager:
        raise HTTPException(
            status_code=404,
            detail="Manager not found"
        )

    if manager.role != "manager":
        raise HTTPException(
            status_code=400,
            detail="Assigned user is not a manager"
        )

    new_restaurant = Restaurant(
        name=restaurant.name,
        address=restaurant.address,
        phone=restaurant.phone,
        cuisine_type=restaurant.cuisine_type,
        manager_id=restaurant.manager_id
    )

    db.add(new_restaurant)
    db.commit()
    db.refresh(new_restaurant)

    return new_restaurant


# view restaurants

@router.get("/restaurants", response_model=list[RestaurantResponse])
def view_restaurants(skip: int = 0, limit: int = 10, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    restaurants = db.query(Restaurant).filter(Restaurant.is_deleted == False).offset(skip).limit(limit).all()

    if restaurants:
        return restaurants

    raise HTTPException(
        status_code=404,
        detail="No restaurants found"
    )


# get restaurant by id

@router.get("/restaurants/{restaurant_id}", response_model=RestaurantResponse)
def get_restaurant(restaurant_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    restaurant = db.query(Restaurant).filter(Restaurant.id == restaurant_id, Restaurant.is_deleted == False).first()

    if restaurant:
        return restaurant

    raise HTTPException(
        status_code=404,
        detail="Restaurant not found"
    )


# update restaurant

@router.put("/restaurants/{restaurant_id}", response_model=RestaurantResponse)
def update_restaurant(restaurant_id: int, restaurant_data: RestaurantUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    if current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Only admin can update restaurants"
        )

    restaurant = db.query(Restaurant).filter(Restaurant.id == restaurant_id, Restaurant.is_deleted == False).first()

    if not restaurant:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found"
        )

    if restaurant_data.manager_id:

        manager = db.query(User).filter(User.id == restaurant_data.manager_id).first()

        if not manager:
            raise HTTPException(
                status_code=404,
                detail="Manager not found"
            )

        if manager.role != "manager":
            raise HTTPException(
                status_code=400,
                detail="Assigned user is not a manager"
            )

    update_data = restaurant_data.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(restaurant, key, value)

    db.commit()
    db.refresh(restaurant)

    return restaurant


# delete restaurant

@router.delete("/restaurants/{restaurant_id}")
def delete_restaurant(restaurant_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    if current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Only admin can delete restaurants"
        )

    restaurant = db.query(Restaurant).filter(Restaurant.id == restaurant_id, Restaurant.is_deleted == False).first()

    if not restaurant:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found"
        )

    restaurant.is_deleted = True

    db.commit()

    return {
        "message": "Restaurant deleted successfully"
    }


# search restaurant by name

@router.get("/restaurants/search")
def search_restaurant(name: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    restaurants = db.query(Restaurant).filter(Restaurant.name.ilike(f"%{name}%"), Restaurant.is_deleted == False).all()

    if restaurants:
        return restaurants

    raise HTTPException(
        status_code=404,
        detail="No restaurants found"
    )