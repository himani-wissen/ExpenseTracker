from fastapi import FastAPI

from app.api.routers.auth import router as auth_router
from app.api.routers.category import router as category_router
from app.api.routers.transaction import router as transaction_router

app = FastAPI(
    title="Expense Tracker API",
    version="1.0.0",
)

app.include_router(auth_router)
app.include_router(category_router)
app.include_router(transaction_router)


@app.get("/health")
def health():
    return {"status": "healthy"}