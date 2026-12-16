from fastapi import APIRouter
from app.modules.organizations.routes import router as org_router
from app.modules.auth.routes import router as auth_router
from app.modules.users.routes import router as user_router
from app.modules.projects.routes import router as project_router
from app.modules.api_keys.routes import router as apikey_router
from app.modules.api_keys.routes import router as endpoint_router
from app.modules.events.routes import router as event_router
from app.modules.subscriptions.routes import router as subscription_router


api_router = APIRouter()
api_router.include_router(org_router)
api_router.include_router(auth_router)
api_router.include_router(user_router)
api_router.include_router(project_router)
api_router.include_router(apikey_router)
api_router.include_router(endpoint_router)
api_router.include_router(event_router)
api_router.include_router(subscription_router)

@api_router.get("/", tags=["Root"])
async def root() -> dict[str, str | bool]: 
    return {
        "success": True, 
        "message": "Welcome to book shop API"
    }

