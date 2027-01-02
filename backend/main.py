from fastapi import FastAPI
from fastapi.responses import JSONResponse
from botocore.exceptions import BotoCoreError, ClientError

from backend.aws_connection import check_aws_connection
from backend.resource_discovery import (
    discover_ec2_instances,
    discover_ebs_volumes,
    discover_ebs_snapshots
)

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


@app.get("/aws/resources/ec2")
def ec2_resources():
    try:
        return discover_ec2_instances()

    except (BotoCoreError, ClientError):
        return JSONResponse(
            status_code=503,
            content={
                "status": "error",
                "message": "Unable to discover EC2 instances"
            }
        )


@app.get("/aws/resources/ebs")
def ebs_resources():
    try:
        return discover_ebs_volumes()

    except (BotoCoreError, ClientError):
        return JSONResponse(
            status_code=503,
            content={
                "status": "error",
                "message": "Unable to discover EBS volumes"
            }
        )


@app.get("/aws/resources/snapshots")
def snapshot_resources():
    try:
        return discover_ebs_snapshots()

    except (BotoCoreError, ClientError):
        return JSONResponse(
            status_code=503,
            content={
                "status": "error",
                "message": "Unable to discover EBS snapshots"
            }
        )
