from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict
from pymongo import MongoClient

app = FastAPI(title="Electronics AI Shopping Assistant")

client = MongoClient("mongodb://localhost:27017/")
db = client["electronics_db"]


products = db["products"]
users = db["users"]

class User(BaseModel):
    name: str
    email: str
    password: str

class Product(BaseModel):
    name: str
    category: str
    brand: str
    price: float
    rating: float
    specs: Dict[str, str]

class Chat(BaseModel):
    message: str

class Compare(BaseModel):
    products: List[str]

def seed_data():

    if users.count_documents({}) == 0:
        users.insert_many([
            {
                "name": "Jagdish",
                "email": "jagdish@gmail.com",
                "password": "123456"
            },
            {
                "name": "Rahul",
                "email": "rahul@gmail.com",
                "password": "password"
            }
        ])


    if products.count_documents({}) == 0:
        products.insert_many([

          
            {
                "name": "iPhone 15",
                "category": "Mobile",
                "brand": "Apple",
                "price": 79999,
                "rating": 4.8,
                "specs": {
                    "RAM": "8GB",
                    "Storage": "256GB",
                    "Camera": "48MP"
                }
            },
            {
                "name": "Samsung Galaxy S23",
                "category": "Mobile",
                "brand": "Samsung",
                "price": 69999,
                "rating": 4.7,
                "specs": {
                    "RAM": "8GB",
                    "Storage": "128GB"
                }
            },
            {
                "name": "OnePlus 12",
                "category": "Mobile",
                "brand": "OnePlus",
                "price": 64999,
                "rating": 4.6,
                "specs": {
                    "RAM": "12GB",
                    "Storage": "256GB",
                    "Battery": "5400mAh"
                }
            },

            
            {
                "name": "Dell XPS 15",
                "category": "Laptop",
                "brand": "Dell",
                "price": 129999,
                "rating": 4.6,
                "specs": {
                    "RAM": "16GB",
                    "Processor": "Intel i7",
                    "Storage": "1TB SSD"
                }
            },
            {
                "name": "HP Pavilion 14",
                "category": "Laptop",
                "brand": "HP",
                "price": 65999,
                "rating": 4.4,
                "specs": {
                    "RAM": "8GB",
                    "Processor": "Intel i5",
                    "Storage": "512GB SSD"
                }
            },

            
            {
                "name": "Lenovo IdeaCentre 3",
                "category": "Computer",
                "brand": "Lenovo",
                "price": 54999,
                "rating": 4.3,
                "specs": {
                    "Processor": "Ryzen 5",
                    "RAM": "8GB",
                    "Storage": "1TB HDD"
                }
            },
            {
                "name": "HP All-in-One PC",
                "category": "Computer",
                "brand": "HP",
                "price": 72999,
                "rating": 4.5,
                "specs": {
                    "Processor": "Intel i5",
                    "RAM": "16GB",
                    "Display": "23.8 inch"
                }
            },

            
            {
                "name": "Samsung Crystal UHD 55",
                "category": "TV",
                "brand": "Samsung",
                "price": 57999,
                "rating": 4.6,
                "specs": {
                    "Resolution": "4K",
                    "Size": "55 inch",
                    "OS": "Tizen"
                }
            },
            {
                "name": "LG OLED CX",
                "category": "TV",
                "brand": "LG",
                "price": 149999,
                "rating": 4.8,
                "specs": {
                    "Resolution": "4K OLED",
                    "Size": "55 inch",
                    "OS": "webOS"
                }
            },

            
            {
                "name": "LG Double Door 260L",
                "category": "Fridge",
                "brand": "LG",
                "price": 28999,
                "rating": 4.5,
                "specs": {
                    "Capacity": "260L",
                    "Energy Rating": "3 Star",
                    "Type": "Frost Free"
                }
            },
            {
                "name": "Samsung Convertible 345L",
                "category": "Fridge",
                "brand": "Samsung",
                "price": 39999,
                "rating": 4.6,
                "specs": {
                    "Capacity": "345L",
                    "Energy Rating": "5 Star",
                    "Type": "Convertible"
                }
            },

            
            {
                "name": "Havells Andria Ceiling Fan",
                "category": "Fan",
                "brand": "Havells",
                "price": 3499,
                "rating": 4.4,
                "specs": {
                    "Type": "Ceiling Fan",
                    "Sweep": "1200mm",
                    "Power": "75W"
                }
            },
            {
                "name": "Orient Electric Wall Fan",
                "category": "Fan",
                "brand": "Orient",
                "price": 2899,
                "rating": 4.3,
                "specs": {
                    "Type": "Wall Fan",
                    "Sweep": "400mm"
                }
            }
        ])

seed_data()


@app.post("/api/auth/register")
def register(user: User):
    if users.find_one({"email": user.email}):
        raise HTTPException(status_code=400, detail="User already exists")
    users.insert_one(user.dict())
    return {"message": "User registered successfully"}


@app.post("/api/products")
def add_product(product: Product):
    products.insert_one(product.dict())
    return {"message": "Electronics product added"}

@app.get("/api/products")
def get_all_products():
    return list(products.find({}, {"_id": 0}))

@app.get("/api/products/category/{category}")
def get_by_category(category: str):
    return list(products.find({"category": category}, {"_id": 0}))

@app.put("/api/products/{name}")
def update_product(name: str, product: Product):
    result = products.update_one({"name": name}, {"$set": product.dict()})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Product not found")
    return {"message": "Product updated"}

@app.delete("/api/products/{name}")
def delete_product(name: str):
    products.delete_one({"name": name})
    return {"message": "Product deleted"}


@app.post("/api/ai/chat")
def ai_chat(chat: Chat):
    text = chat.message.lower()
    data = list(products.find({}, {"_id": 0}))

    for category in ["mobile", "laptop", "tv", "fridge", "fan", "computer"]:
        if category in text:
            return {
                "reply": sorted(
                    [p for p in data if p["category"].lower() == category],
                    key=lambda x: x["rating"],
                    reverse=True
                )[:3]
            }

    return {"reply": "Ask about mobiles, laptops, TVs, fridges, fans, or computers"}


@app.get("/api/ai/recommend")
def recommend(category: str, max_price: float):
    result = products.find(
        {"category": category, "price": {"$lte": max_price}},
        {"_id": 0}
    ).sort("rating", -1).limit(5)

    return {"recommendations": list(result)}

@app.post("/api/ai/compare")
def compare_products(data: Compare):
    output = {}
    for name in data.products:
        product = products.find_one({"name": name}, {"_id": 0})
        if product:
            output[name] = product
    return {"comparison": output}
