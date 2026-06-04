from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import User
from app.schema.shema import (
    UserCreate,
    UserLogin,
    UserUpdate,
    UserResponse,
    Token
)

from app.auth import (
    hash_password,
    authenticate_user,
    create_access_token,
    get_current_user,
    admin_required
)

router = APIRouter(tags=["Users"])


# register user

@router.post("/register", response_model=UserResponse)
def register_user(user: UserCreate, db: Session = Depends(get_db)):

    existing_email = db.query(User).filter(
        User.email == user.email
    ).first()

    if existing_email:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    existing_username = db.query(User).filter(
        User.username == user.username
    ).first()

    if existing_username:
        raise HTTPException(
            status_code=400,
            detail="Username already exists"
        )

    if user.role not in ["admin", "manager", "customer"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid role"
        )

    new_user = User(
        username=user.username,
        email=user.email,
        password=hash_password(user.password),
        role=user.role
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


# login user

@router.post("/login", response_model=Token)
def login_user(user: UserLogin, db: Session = Depends(get_db)):

    authenticated_user = authenticate_user(
        user.email,
        user.password,
        db
    )

    if not authenticated_user:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    access_token = create_access_token(
        data={
            "user_id": authenticated_user.id,
            "role": authenticated_user.role
        }
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


# view users

@router.get("/users", response_model=list[UserResponse])
def view_users(skip: int = 0, limit: int = 10, db: Session = Depends(get_db), current_user: User = Depends(admin_required)):

    users = db.query(User).offset(skip).limit(limit).all()

    if users:
        return users

    raise HTTPException(
        status_code=404,
        detail="No users found"
    )


# get user by id

@router.get("/users/{user_id}", response_model=UserResponse)
def get_user(user_id: int, db: Session = Depends(get_db), current_user: User = Depends(admin_required)):

    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if user:
        return user

    raise HTTPException(
        status_code=404,
        detail="User not found"
    )


# update user

@router.put("/users/{user_id}", response_model=UserResponse)
def update_user(user_id: int, user_data: UserUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    if current_user.role != "admin" and current_user.id != user_id:
        raise HTTPException(
            status_code=403,
            detail="Access denied"
        )

    if user_data.email:

        existing_email = db.query(User).filter(
            User.email == user_data.email,
            User.id != user_id
        ).first()

        if existing_email:
            raise HTTPException(
                status_code=400,
                detail="Email already exists"
            )

    if user_data.username:

        existing_username = db.query(User).filter(
            User.username == user_data.username,
            User.id != user_id
        ).first()

        if existing_username:
            raise HTTPException(
                status_code=400,
                detail="Username already exists"
            )

    if user_data.role:

        if user_data.role not in ["admin", "manager", "customer"]:
            raise HTTPException(
                status_code=400,
                detail="Invalid role"
            )

    update_data = user_data.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(user, key, value)

    db.commit()
    db.refresh(user)

    return user


# delete user

@router.delete("/users/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db), current_user: User = Depends(admin_required)):

    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    db.delete(user)

    db.commit()

    return {
        "message": "User deleted successfully"
    }


# get current logged in user

@router.get("/me", response_model=UserResponse)
def get_my_profile(current_user: User = Depends(get_current_user)):

    return current_user


# search user by username

@router.get("/users/search")
def search_user(username: str, db: Session = Depends(get_db), current_user: User = Depends(admin_required)):

    users = db.query(User).filter(
        User.username.ilike(f"%{username}%")
    ).all()

    if users:
        return users

    raise HTTPException(
        status_code=404,
        detail="No users found"
    )