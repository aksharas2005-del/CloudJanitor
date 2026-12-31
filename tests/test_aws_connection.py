
from unittest.mock import patch
from botocore.exceptions import NoCredentialsError
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


@patch("backend.aws_connection.boto3.client")
def test_aws_connection_success(mock_client):
    mock_client.return_value.get_caller_identity.return_value = {}

    response = client.get("/aws/status")

    assert response.status_code == 200
    assert response.json()["status"] == "connected"
    assert response.json()["region"] == "ap-south-1"

    mock_client.assert_called_once_with(
        "sts", region_name="ap-south-1"
    )
    mock_client.return_value.get_caller_identity.assert_called_once()


@patch("backend.aws_connection.boto3.client")
def test_aws_connection_failure(mock_client):
    mock_client.return_value.get_caller_identity.side_effect = (
        NoCredentialsError()
    )

    response = client.get("/aws/status")

    assert response.status_code == 503
    assert response.json()["status"] == "disconnected"
    assert response.json()["message"] == "Unable to connect to AWS"
