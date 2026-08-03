from fastapi import FastAPI

app = FastAPI(
    title="Expense Tracker API",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Expense Tracker Backend Running"
    }