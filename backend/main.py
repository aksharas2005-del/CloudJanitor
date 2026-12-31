
from fastapi import FastAPI

app = FastAPI(
    title="CloudJanitor API",
    description="AWS Cloud Infrastructure Management and Cost Optimization",
    version="0.1.0"
)


@app.get("/")
def home():
    return {
        "application": "CloudJanitor",
        "version": "0.1.0",
        "message": "Welcome to CloudJanitor API"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "cloudjanitor-backend"
    }
