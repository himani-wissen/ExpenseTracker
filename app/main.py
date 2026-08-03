from app.api.v1.auth import router as auth_router
from app.api.v1.category import router as category_router

app.include_router(auth_router)
app.include_router(category_router)