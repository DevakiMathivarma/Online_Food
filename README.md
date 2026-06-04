# Online Food Ordering System

## Project Overview

The Online Food Ordering System is a backend application developed using FastAPI, SQLAlchemy, and MySQL/SQLite. The system allows administrators to manage restaurants, managers to manage food items, customers to place orders, and users to authenticate using JWT-based authentication.

The application follows REST API principles and includes role-based access control, soft delete functionality, pagination, search features, and analytical reports.

---

## Technologies Used

* Python 3.x
* FastAPI
* SQLAlchemy ORM
* Pydantic
* JWT Authentication
* MySQL / SQLite
* Swagger UI
* Uvicorn

---

## Features

### Authentication

* User Registration
* User Login
* JWT Token Generation
* Role-Based Authorization
* Current Logged-In User Information

### User Management

* Register User
* Login User
* View Users
* View User by ID
* Update User
* Delete User
* Search User

### Restaurant Management

* Add Restaurant
* View Restaurants
* View Restaurant by ID
* Update Restaurant
* Delete Restaurant (Soft Delete)
* Search Restaurant

### Food Item Management

* Add Food Item
* View Food Items
* View Food Item by ID
* Update Food Item
* Delete Food Item (Soft Delete)
* Search Food Item

### Customer Management

* Add Customer
* View Customers
* View Customer by ID
* Update Customer
* Delete Customer (Soft Delete)
* Search Customer

### Order Management

* Place Order
* View Orders
* View Order by ID
* Update Order Status
* Cancel Order
* Search Orders

### Reports

* Top Selling Food Items
* Total Revenue Report
* Customers With More Than 3 Orders
* Most Popular Restaurant
* Daily Order Report
* Food Item Ranking Using Window Functions

---

## Project Structure

app/

├── main.py

├── db.py

├── auth.py

├── models.py

├── schema/

│   └── shema.py

├── routes/

│   ├── users.py

│   ├── restaurants.py

│   ├── food_items.py

│   ├── customers.py

│   ├── orders.py

│   └── reports.py

├── .env

└── requirements.txt

---

## Database Tables

### Users

Stores authentication and authorization information.

Fields:

* id
* username
* email
* password
* role
* is_active
* created_at

### Restaurants

Stores restaurant information.

Fields:

* id
* name
* address
* phone
* cuisine_type
* manager_id
* is_deleted
* created_at

### Food Items

Stores food item information.

Fields:

* id
* name
* description
* price
* available_quantity
* restaurant_id
* is_deleted
* created_at

### Customers

Stores customer information.

Fields:

* id
* name
* email
* phone
* address
* is_deleted
* created_at

### Orders

Stores order information.

Fields:

* id
* customer_id
* restaurant_id
* status
* total_amount
* created_at
* updated_at

### Order Items

Stores ordered food items.

Fields:

* id
* order_id
* food_item_id
* quantity
* price
* subtotal

---

## Roles

### Admin

Permissions:

* Manage Users
* Manage Restaurants
* Manage Food Items
* View Customers
* Manage Orders
* View Reports

### Manager

Permissions:

* Manage Food Items
* View Restaurants
* View Orders

### Customer

Permissions:

* Place Orders
* View Orders
* Manage Profile

---

## Business Rules

### Customer Validation

Customer must exist before placing an order.

### Food Item Validation

Food item must exist before ordering.

### Stock Validation

Ordered quantity cannot exceed available quantity.

### Order Total Calculation

Order total amount is calculated automatically based on food item price and quantity.

### Order Cancellation

Cancelled orders cannot be modified.

### Inventory Management

Food item stock is automatically reduced when an order is placed.

Food item stock is restored when an order is cancelled.

### Soft Delete

Restaurants, Food Items, and Customers are soft deleted using the is_deleted field.

---

## API Endpoints

### Authentication

POST /register

POST /login

GET /me

---

### Users

GET /users

GET /users/{user_id}

PUT /users/{user_id}

DELETE /users/{user_id}

GET /users/search

---

### Restaurants

POST /restaurants

GET /restaurants

GET /restaurants/{restaurant_id}

PUT /restaurants/{restaurant_id}

DELETE /restaurants/{restaurant_id}

GET /restaurants/search

---

### Food Items

POST /food-items

GET /food-items

GET /food-items/{food_item_id}

PUT /food-items/{food_item_id}

DELETE /food-items/{food_item_id}

GET /food-items/search

---

### Customers

POST /customers

GET /customers

GET /customers/{customer_id}

PUT /customers/{customer_id}

DELETE /customers/{customer_id}

GET /customers/search

---

### Orders

POST /orders

GET /orders

GET /orders/{order_id}

PUT /orders/{order_id}/status

PUT /orders/{order_id}/cancel

GET /orders/search

---

### Reports

GET /reports/top-selling-food-items

GET /reports/total-revenue

GET /reports/top-customers

GET /reports/most-popular-restaurant

GET /reports/daily-order-report

GET /reports/food-item-ranking

---

## Running the Project

### Install Dependencies

pip install -r requirements.txt

### Run Server

uvicorn app.main:app --reload

### Swagger Documentation

Open:

http://127.0.0.1:8000/docs

### ReDoc Documentation

Open:

http://127.0.0.1:8000/redoc

---

## Bonus Features Implemented

* JWT Authentication
* Role-Based Authorization
* Pagination
* Search and Filters
* Soft Delete
* Swagger Documentation
* SQL Reporting Queries
* Window Functions

---


