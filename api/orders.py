from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional

from models.Order import OrderStatus
from models.User import User
from schemas.order import OrderInDB, OrderCreate, OrderUpdate
from services.auth import get_current_active_user
from services.order import get_orders, get_order, create_order, update_order_status, cancel_order
from database import get_db

router = APIRouter()

@router.get("/", response_model=List[OrderInDB])
def read_orders(
        skip: int = 0,
        limit: int = 100,
        user_id: Optional[int] = None,
        status: Optional[OrderStatus] = None,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_active_user)
):
    if current_user.role != "admin" and user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to view these orders")
    orders = get_orders(db, skip=skip, limit=limit, user_id=user_id, status=status)
    return orders

@router.get("/{order_id}", response_model=OrderInDB)
def read_order(order_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    db_order = get_order(db, order_id=order_id)
    if db_order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    if current_user.role != "admin" and db_order.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to view this order")
    return db_order

@router.post("/", response_model=OrderInDB)
def create_new_order(
        order: OrderCreate,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_active_user)
):
    return create_order(db=db, order=order, user_id=current_user.id)

@router.put("/{order_id}/status", response_model=OrderInDB)
def update_order_status_(
        order_id: int,
        order_update: OrderUpdate,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_active_user)
):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Only admins can update order status")
    db_order = get_order(db, order_id=order_id)
    if db_order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return update_order_status(db=db, order_id=order_id, status=order_update.status)


@router.put("/{order_id}/cancel", response_model=OrderInDB)
def cancel_existing_order(order_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    db_order = get_order(db, order_id=order_id)
    if db_order is None:
        raise HTTPException(status_code=404, detail="Order not found")

    if current_user.role != "admin" and db_order.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to cancel this order")

    if not cancel_order(db, order_id=order_id):
        raise HTTPException(
            status_code=400,
            detail="Order cannot be cancelled (either already completed/cancelled or too far in processing)"
        )

    return get_order(db, order_id=order_id)