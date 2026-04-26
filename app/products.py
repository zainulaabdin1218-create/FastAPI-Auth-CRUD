from fastapi import FastAPI, APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
import psycopg2
from psycopg2.extras import RealDictCursor

from app.authorize.dependencies import get_current_user

# ✅ App
app = FastAPI()

# ✅ Router (JWT protected)
router = APIRouter(
    prefix="/products",
    dependencies=[Depends(get_current_user)]
)

# ✅ DB connection
conn = psycopg2.connect(
    host="localhost",
    database="fastapi",
    user="postgres",
    password="honey0343",
    cursor_factory=RealDictCursor
)
cursor = conn.cursor()

# ✅ Model
class Product(BaseModel):
    name: str
    price: int
    inventory: int
    is_bool: Optional[bool] = False


# ✅ GET ALL
@router.get("/")
def get_products():
    cursor.execute("SELECT * FROM products;")
    return {"data": cursor.fetchall()}


# ✅ CREATE
@router.post("/")
def create_product(product: Product):
    cursor.execute(
        """
        INSERT INTO products (name, price, inventory, is_bool)
        VALUES (%s, %s, %s, %s)
        RETURNING *;
        """,
        (product.name, product.price, product.inventory, product.is_bool)
    )
    new_product = cursor.fetchone()
    conn.commit()
    return {"data": new_product}


# ✅ UPDATE
@router.put("/{id}")
def update_product(id: int, product: Product):
    cursor.execute(
        """
        UPDATE products
        SET name=%s, price=%s, inventory=%s, is_bool=%s
        WHERE id=%s
        RETURNING *;
        """,
        (product.name, product.price, product.inventory, product.is_bool, id)
    )
    updated = cursor.fetchone()

    if not updated:
        raise HTTPException(status_code=404, detail="Product not found")

    conn.commit()
    return {"data": updated}


# ✅ DELETE
@router.delete("/{id}")
def delete_product(id: int):
    cursor.execute(
        "DELETE FROM products WHERE id=%s RETURNING *;",
        (id,)
    )
    deleted = cursor.fetchone()

    if not deleted:
        raise HTTPException(status_code=404, detail="Product not found")

    conn.commit()
    return {"data": deleted}


# ✅ Attach router (MUST BE LAST)
app.include_router(router)