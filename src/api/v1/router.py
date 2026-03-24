"""
V1 API Router — объединяет все sub-routers версии v1.
"""

from fastapi import APIRouter

from src.api.v1.users import router as users_router

v1_router = APIRouter(prefix="/api/v1")

# ── Подключение sub-routers ─────────────────────────────

v1_router.include_router(users_router)

# Добавляйте новые роутеры здесь:
# v1_router.include_router(orders_router)
# v1_router.include_router(products_router)
