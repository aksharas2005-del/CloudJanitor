
import boto3
from botocore.exceptions import BotoCoreError, ClientError

AWS_REGION = "ap-south-1"


def check_aws_connection():
    try:
        sts = boto3.client("sts", region_name=AWS_REGION)
        sts.get_caller_identity()

        return {
            "status": "connected",
            "region": AWS_REGION,
            "message": "AWS authentication successful"
        }

    except (BotoCoreError, ClientError):
        return {
            "status": "disconnected",
            "region": AWS_REGION,
            "message": "Unable to connect to AWS"
        }

