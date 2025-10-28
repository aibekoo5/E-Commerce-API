from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional

from models.User import User
from schemas.product import ProductInDB, ProductCreate, ProductUpdate
from services.auth import get_current_active_user
from services.product import get_products, get_product, create_product, update_product, delete_product
from database import get_db

router = APIRouter()

@router.get("/", response_model=List[ProductInDB])
def read_products(
        skip: int = 0,
        limit: int = 100,
        category: Optional[str] = None,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        search: Optional[str] = None,
        db: Session = Depends(get_db)
):
    products = get_products(db, skip=skip, limit=limit, category=category, min_price=min_price, max_price=max_price, search=search)
    return products

@router.get("/{product_id}", response_model=ProductInDB)
def read_product(product_id: int, db: Session = Depends(get_db)):
    db_product = get_product(db, product_id=product_id)
    if db_product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return db_product

@router.post("/", response_model=ProductInDB)
def create_new_product(product: ProductCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Only admins can create products")
    return create_product(db=db, product=product)

@router.put("/{product_id}", response_model=ProductInDB)
def update_existing_product(product_id: int, product: ProductUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Only admins can update products")
    db_product = get_product(db, product_id=product_id)
    if db_product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return update_product(db=db, product_id=product_id, product=product)

@router.delete("/{product_id}")
def delete_existing_product(product_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Only admins can delete products")
    db_product = get_product(db, product_id=product_id)
    if db_product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    delete_product(db, product_id=product_id)
    return {"ok": True}