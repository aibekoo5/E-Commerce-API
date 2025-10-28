from typing import Optional

from sqlalchemy.orm import Session
from models.Order import Order, OrderItem, OrderStatus
from schemas.order import OrderCreate


def get_order(db: Session, order_id: int):
    return db.query(Order).filter(Order.id == order_id).first()


def get_orders(
        db: Session,
        skip: int = 0,
        limit: int = 100,
        user_id: Optional[int] = None,
        status: Optional[OrderStatus] = None
):
    query = db.query(Order)

    if user_id is not None:
        query = query.filter(Order.user_id == user_id)
    if status is not None:
        query = query.filter(Order.status == status)

    return query.offset(skip).limit(limit).all()


def create_order(db: Session, order: OrderCreate, user_id: int):
    db_order = Order(
        user_id=user_id,
        total_amount=sum(item.price * item.quantity for item in order.items),
        status=order.status
    )
    db.add(db_order)
    db.commit()
    db.refresh(db_order)

    for item in order.items:
        db_item = OrderItem(
            order_id=db_order.id,
            product_id=item.product_id,
            quantity=item.quantity,
            price=item.price
        )
        db.add(db_item)

    db.commit()
    return db_order


def update_order_status(db: Session, order_id: int, status: OrderStatus):
    db_order = get_order(db, order_id=order_id)
    if not db_order:
        return None

    db_order.status = status
    db.add(db_order)
    db.commit()
    db.refresh(db_order)
    return db_order

def get_order_items(db: Session, order_id: int):
    return db.query(OrderItem).filter(OrderItem.order_id == order_id).all()


def cancel_order(db: Session, order_id: int) -> bool:
    db_order = db.query(Order).filter(Order.id == order_id).first()
    if not db_order:
        return False

    if db_order.status not in [OrderStatus.PENDING, OrderStatus.PROCESSING]:
        return False

    db_order.status = OrderStatus.CANCELLED
    db.add(db_order)

    try:
        db.commit()
        return True
    except Exception:
        db.rollback()
        return False