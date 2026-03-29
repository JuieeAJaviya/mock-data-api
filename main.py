from fastapi import FastAPI, Query
from faker import Faker
import random

app = FastAPI(
    title="Mock Data Generator",
    description="A microservice for generating containerized mock data.",
    version="1.0.0"
)

fake = Faker()

@app.get("/")
def read_root():
    """Welcome endpoint returning available routes."""
    return {
        "message": "Welcome to the Mock Data Generator",
        "routes": [
            "/users?count=<number>",
            "/products?count=<number>"
        ]
    }

@app.get("/users")
def get_users(count: int = Query(default=5, ge=1, le=50)):
    """Generate fake user JSON data."""
    users = []
    for _ in range(count):
        users.append({
            "id": fake.uuid4(),
            "name": fake.name(),
            "email": fake.email(),
            "job_title": fake.job(),
            "country": fake.country()
        })
    return {"users": users}

@app.get("/products")
def get_products(count: int = Query(default=5, ge=1, le=50)):
    """Generate fake product data."""
    products = []
    for _ in range(count):
        products.append({
            "id": fake.uuid4(),
            "product_name": f"{fake.word().capitalize()} {fake.word().capitalize()}",
            "price": round(random.uniform(5.50, 999.99), 2),
            "barcode": fake.ean13(),
            "category": fake.word().capitalize()
        })
    return {"products": products}
