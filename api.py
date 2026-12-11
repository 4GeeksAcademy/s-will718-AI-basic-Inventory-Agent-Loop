"""
FastAPI-based REST API for inventory management.
Manages products stored in CSV format with endpoints for CRUD operations.
"""

import csv
import os
from pathlib import Path
from datetime import datetime
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

# Initialize FastAPI app
app = FastAPI(title="Inventory Agent API", version="1.0.0")

# CSV file paths
DATA_DIR = Path(__file__).parent
PRODUCTS_CSV = DATA_DIR / "products.csv"
LOW_STOCK_THRESHOLD = 10  # Threshold to consider stock as low


# Data models
class Product(BaseModel):
    id: str
    name: str
    quantity: int
    unit: str


class ProductCreate(BaseModel):
    name: str
    quantity: int
    unit: str


class StockUpdate(BaseModel):
    quantity_change: int


# Initialize CSV file with headers if it doesn't exist
def init_csv():
    if not PRODUCTS_CSV.exists():
        with open(PRODUCTS_CSV, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["id", "name", "quantity", "unit"])
            writer.writeheader()
            # Add some initial products
            writer.writerows([
                {"id": "coffee_arabica", "name": "Arabica Coffee", "quantity": 50, "unit": "bags"},
                {"id": "coffee_robusta", "name": "Robusta Coffee", "quantity": 30, "unit": "bags"},
                {"id": "milk_oat", "name": "Oat Milk", "quantity": 20, "unit": "cartons"},
                {"id": "milk_almond", "name": "Almond Milk", "quantity": 15, "unit": "cartons"},
                {"id": "sugar", "name": "Sugar", "quantity": 100, "unit": "kg"},
                {"id": "chocolate", "name": "Dark Chocolate", "quantity": 8, "unit": "boxes"},
            ])


# Read products from CSV
def read_products() -> list[dict]:
    if not PRODUCTS_CSV.exists():
        init_csv()
    products = []
    with open(PRODUCTS_CSV, "r") as f:
        reader = csv.DictReader(f)
        for row in reader:
            products.append({
                "id": row["id"],
                "name": row["name"],
                "quantity": int(row["quantity"]),
                "unit": row["unit"]
            })
    return products


# Write products to CSV
def write_products(products: list[dict]):
    with open(PRODUCTS_CSV, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["id", "name", "quantity", "unit"])
        writer.writeheader()
        writer.writerows(products)


# API Endpoints

@app.on_event("startup")
async def startup_event():
    """Initialize CSV file on startup"""
    init_csv()


@app.get("/products", response_model=list[Product])
async def list_products():
    """List all products in inventory"""
    products = read_products()
    return [Product(**p) for p in products]


@app.post("/products", response_model=Product)
async def create_product(product: ProductCreate):
    """Register a new product in inventory"""
    products = read_products()
    
    # Generate ID from product name (lowercase, replace spaces with underscores)
    new_id = product.name.lower().replace(" ", "_")
    
    # Check if product already exists
    if any(p["id"] == new_id for p in products):
        raise HTTPException(status_code=400, detail=f"Product '{product.name}' already exists")
    
    new_product = {
        "id": new_id,
        "name": product.name,
        "quantity": product.quantity,
        "unit": product.unit
    }
    
    products.append(new_product)
    write_products(products)
    
    return Product(**new_product)


@app.get("/products/{product_id}", response_model=Product)
async def get_product(product_id: str):
    """Get details of a specific product"""
    products = read_products()
    for product in products:
        if product["id"] == product_id:
            return Product(**product)
    raise HTTPException(status_code=404, detail=f"Product '{product_id}' not found")


@app.put("/products/{product_id}", response_model=Product)
async def update_stock(product_id: str, update: StockUpdate):
    """Update stock level for a product (positive or negative change)"""
    products = read_products()
    
    for product in products:
        if product["id"] == product_id:
            new_quantity = product["quantity"] + update.quantity_change
            if new_quantity < 0:
                raise HTTPException(status_code=400, detail="Stock cannot be negative")
            product["quantity"] = new_quantity
            write_products(products)
            return Product(**product)
    
    raise HTTPException(status_code=404, detail=f"Product '{product_id}' not found")


@app.get("/products/status/low-stock")
async def get_low_stock_alerts():
    """Get list of products with low stock (below threshold)"""
    products = read_products()
    low_stock = [
        {
            "id": p["id"],
            "name": p["name"],
            "quantity": p["quantity"],
            "unit": p["unit"],
            "threshold": LOW_STOCK_THRESHOLD
        }
        for p in products if p["quantity"] < LOW_STOCK_THRESHOLD
    ]
    return {
        "low_stock_items": low_stock,
        "count": len(low_stock),
        "timestamp": datetime.now().isoformat()
    }


@app.get("/products/search/{query}")
async def search_products(query: str):
    """Search products by name"""
    products = read_products()
    query_lower = query.lower()
    matches = [
        Product(**p) for p in products
        if query_lower in p["name"].lower() or query_lower in p["id"].lower()
    ]
    if not matches:
        raise HTTPException(status_code=404, detail=f"No products matching '{query}' found")
    return matches


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "ok", "timestamp": datetime.now().isoformat()}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
