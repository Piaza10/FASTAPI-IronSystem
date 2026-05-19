from fastapi import APIRouter

order_router = APIRouter(prefix="/IronSystem", tags=['IronSystem'])

@order_router.get("/")
async def home():
    return {"message": "IronSystem"}


@order_router.get("/health")
async def check_health():
    return {"status": "ok"}
