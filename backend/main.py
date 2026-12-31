
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from backend.aws_connection import check_aws_connection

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


@app.get("/aws/status")
def aws_status():
    result = check_aws_connection()

    if result["status"] == "disconnected":
        return JSONResponse(
            status_code=503,
            content=result
        )

    return result
