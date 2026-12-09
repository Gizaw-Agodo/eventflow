from fastapi import APIRouter
from app.modules.organizations.router import router as org_router


api_router = APIRouter()
api_router.include_router(org_router)

@api_router.get("/", tags=["Root"])
async def root() -> dict[str, str | bool]: 
    return {
        "success": True, 
        "message": "Welcome to book shop API"
    }

