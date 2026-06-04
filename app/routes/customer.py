from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Customer, User
from app.schema.shema import CustomerCreate, CustomerUpdate, CustomerResponse
from app.auth import get_current_user

router = APIRouter(tags=["Customers"])


# add customer

@router.post("/customers", response_model=CustomerResponse)
def create_customer(customer: CustomerCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    existing_email = db.query(Customer).filter(
        Customer.email == customer.email,
        Customer.is_deleted.is_(False)
    ).first()

    if existing_email:
        raise HTTPException(
            status_code=400,
            detail="Customer email already exists"
        )

    existing_phone = db.query(Customer).filter(
        Customer.phone == customer.phone,
        Customer.is_deleted.is_(False)
    ).first()

    if existing_phone:
        raise HTTPException(
            status_code=400,
            detail="Customer phone already exists"
        )

    if not customer.name.strip():
        raise HTTPException(
            status_code=400,
            detail="Customer name cannot be empty"
        )

    new_customer = Customer(
        name=customer.name,
        email=customer.email,
        phone=customer.phone,
        address=customer.address
    )

    db.add(new_customer)
    db.commit()
    db.refresh(new_customer)

    return new_customer


# view customers

@router.get("/customers", response_model=list[CustomerResponse])
def view_customers(skip: int = 0, limit: int = 10, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    customers = db.query(Customer).filter(
        Customer.is_deleted.is_(False)
    ).offset(skip).limit(limit).all()

    if customers:
        return customers

    raise HTTPException(
        status_code=404,
        detail="No customers found"
    )


# get customer by id

@router.get("/customers/{customer_id}", response_model=CustomerResponse)
def get_customer(customer_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    customer = db.query(Customer).filter(
        Customer.id == customer_id,
        Customer.is_deleted.is_(False)
    ).first()

    if customer:
        return customer

    raise HTTPException(
        status_code=404,
        detail="Customer not found"
    )


# update customer

@router.put("/customers/{customer_id}", response_model=CustomerResponse)
def update_customer(customer_id: int, customer_data: CustomerUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    customer = db.query(Customer).filter(
        Customer.id == customer_id,
        Customer.is_deleted.is_(False)
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    if customer_data.email:

        existing_email = db.query(Customer).filter(
            Customer.email == customer_data.email,
            Customer.id != customer_id,
            Customer.is_deleted.is_(False)
        ).first()

        if existing_email:
            raise HTTPException(
                status_code=400,
                detail="Customer email already exists"
            )

    if customer_data.phone:

        existing_phone = db.query(Customer).filter(
            Customer.phone == customer_data.phone,
            Customer.id != customer_id,
            Customer.is_deleted.is_(False)
        ).first()

        if existing_phone:
            raise HTTPException(
                status_code=400,
                detail="Customer phone already exists"
            )

    update_data = customer_data.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(customer, key, value)

    db.commit()
    db.refresh(customer)

    return customer


# delete customer

@router.delete("/customers/{customer_id}")
def delete_customer(customer_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    customer = db.query(Customer).filter(
        Customer.id == customer_id,
        Customer.is_deleted.is_(False)
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    customer.is_deleted = True

    db.commit()

    return {
        "message": "Customer deleted successfully"
    }


# search customer by name

@router.get("/customers/search")
def search_customer(name: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    customers = db.query(Customer).filter(
        Customer.name.ilike(f"%{name}%"),
        Customer.is_deleted.is_(False)
    ).all()

    if customers:
        return customers

    raise HTTPException(
        status_code=404,
        detail="No customers found"
    )