from fastapi import APIRouter

router = APIRouter()

from .auth import router as auth_router
from .users import router as users_router
from .products import router as products_router
from .orders import router as orders_router
from .files import router as files_router

router.include_router(auth_router, prefix="/auth", tags=["auth"])
router.include_router(users_router, prefix="/users", tags=["users"])
router.include_router(products_router, prefix="/products", tags=["products"])
router.include_router(orders_router, prefix="/orders", tags=["orders"])
router.include_router(files_router, prefix="/files", tags=["files"])

