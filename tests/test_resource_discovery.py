from botocore.exceptions import NoCredentialsError
from unittest.mock import patch
from fastapi.testclient import TestClient
from backend.main import app
from datetime import datetime, timezone

client = TestClient(app)


@patch("backend.resource_discovery.boto3.client")
def test_ec2_discovery(mock_client):

    mock_client.return_value.get_paginator.return_value.paginate.return_value = [
        {
            "Reservations": [
                {
                    "Instances": [
                        {
                            "InstanceId": "i-test123",
                            "InstanceType": "t3.micro",
                            "State": {"Name": "stopped"},
                            "Placement": {
                                "AvailabilityZone": "ap-south-1a"
                            }
                        }
                    ]
                }
            ]
        }
    ]

    response = client.get("/aws/resources/ec2")

    assert response.status_code == 200

    data = response.json()

    assert data["total_instances"] == 1
    assert data["instances"][0]["instance_id"] == "i-test123"
    assert data["instances"][0]["state"] == "stopped"


@patch("backend.resource_discovery.boto3.client")
def test_ebs_discovery(mock_client):

    mock_client.return_value.get_paginator.return_value.paginate.return_value = [
        {
            "Volumes": [
                {
                    "VolumeId": "vol-test001",
                    "VolumeType": "gp3",
                    "Size": 10,
                    "State": "in-use",
                    "AvailabilityZone": "ap-south-1a",
                    "Encrypted": True,
                    "Attachments": [
                        {"InstanceId": "i-test123"}
                    ]
                },
                {
                    "VolumeId": "vol-test002",
                    "VolumeType": "gp3",
                    "Size": 20,
                    "State": "available",
                    "AvailabilityZone": "ap-south-1a",
                    "Encrypted": False,
                    "Attachments": []
                }
            ]
        }
    ]

    response = client.get("/aws/resources/ebs")

    assert response.status_code == 200

    data = response.json()

    assert data["total_volumes"] == 2

    assert data["volumes"][0]["state"] == "in-use"
    assert data["volumes"][0]["size_gib"] == 10
    assert data["volumes"][0]["encrypted"] is True
    assert data["volumes"][0]["attached_instances"] == [
        "i-test123"
    ]

    assert data["volumes"][1]["state"] == "available"
    assert data["volumes"][1]["size_gib"] == 20
    assert data["volumes"][1]["encrypted"] is False
    assert data["volumes"][1]["attached_instances"] == []


@patch("backend.resource_discovery.boto3.client")
def test_ec2_empty_response(mock_client):

    mock_client.return_value.get_paginator.return_value.paginate.return_value = [
        {"Reservations": []}
    ]

    response = client.get("/aws/resources/ec2")

    assert response.status_code == 200
    assert response.json()["total_instances"] == 0
    assert response.json()["instances"] == []


@patch("backend.resource_discovery.boto3.client")
def test_ebs_empty_response(mock_client):

    mock_client.return_value.get_paginator.return_value.paginate.return_value = [
        {"Volumes": []}
    ]

    response = client.get("/aws/resources/ebs")

    assert response.status_code == 200
    assert response.json()["total_volumes"] == 0
    assert response.json()["volumes"] == []


@patch("backend.resource_discovery.boto3.client")
def test_ec2_discovery_failure(mock_client):

    mock_client.side_effect = NoCredentialsError()

    response = client.get("/aws/resources/ec2")

    assert response.status_code == 503
    assert response.json()["status"] == "error"
    assert response.json()["message"] == (
        "Unable to discover EC2 instances"
    )


@patch("backend.resource_discovery.boto3.client")
def test_ebs_discovery_failure(mock_client):

    mock_client.side_effect = NoCredentialsError()

    response = client.get("/aws/resources/ebs")

    assert response.status_code == 503
    assert response.json()["status"] == "error"
    assert response.json()["message"] == (
        "Unable to discover EBS volumes"
    )


@patch("backend.resource_discovery.boto3.client")
def test_ec2_pagination(mock_client):

    pages = []

    for number in range(1, 4):
        pages.append({
            "Reservations": [
                {
                    "Instances": [
                        {
                            "InstanceId": f"i-test{number}",
                            "InstanceType": "t3.micro",
                            "State": {"Name": "running"},
                            "Placement": {
                                "AvailabilityZone": "ap-south-1a"
                            }
                        }
                    ]
                }
            ]
        })

    mock_client.return_value.get_paginator.return_value.paginate.return_value = pages

    response = client.get("/aws/resources/ec2")

    assert response.status_code == 200
    assert response.json()["total_instances"] == 3

    assert [
        instance["instance_id"]
        for instance in response.json()["instances"]
    ] == ["i-test1", "i-test2", "i-test3"]


@patch("backend.resource_discovery.boto3.client")
def test_ebs_pagination(mock_client):

    pages = []

    for number in range(1, 4):
        pages.append({
            "Volumes": [
                {
                    "VolumeId": f"vol-test{number}",
                    "VolumeType": "gp3",
                    "Size": 10,
                    "State": "available",
                    "AvailabilityZone": "ap-south-1a",
                    "Encrypted": True,
                    "Attachments": []
                }
            ]
        })

    mock_client.return_value.get_paginator.return_value.paginate.return_value = pages

    response = client.get("/aws/resources/ebs")

    assert response.status_code == 200
    assert response.json()["total_volumes"] == 3

    assert [
        volume["volume_id"]
        for volume in response.json()["volumes"]
    ] == ["vol-test1", "vol-test2", "vol-test3"]


def sample_snapshot(snapshot_id):
    return {
        "SnapshotId": snapshot_id,
        "VolumeId": "vol-test001",
        "VolumeSize": 10,
        "State": "completed",
        "StartTime": datetime(
            2026, 1, 1, tzinfo=timezone.utc
        ),
        "Encrypted": True,
        "Description": "Test backup"
    }


@patch("backend.resource_discovery.boto3.client")
def test_snapshot_discovery(mock_client):

    paginator = mock_client.return_value.get_paginator.return_value

    paginator.paginate.return_value = [
        {"Snapshots": [sample_snapshot("snap-test001")]}
    ]

    response = client.get("/aws/resources/snapshots")

    assert response.status_code == 200

    data = response.json()

    assert data["total_snapshots"] == 1
    assert data["snapshots"][0]["snapshot_id"] == "snap-test001"
    assert data["snapshots"][0]["encrypted"] is True
    assert data["snapshots"][0]["volume_size_gib"] == 10
    assert data["snapshots"][0]["start_time"] == "2026-01-01T00:00:00+00:00"

    paginator.paginate.assert_called_once_with(
        OwnerIds=["self"]
    )


@patch("backend.resource_discovery.boto3.client")
def test_snapshot_empty_response(mock_client):

    mock_client.return_value.get_paginator.return_value.paginate.return_value = [
        {"Snapshots": []}
    ]

    response = client.get("/aws/resources/snapshots")

    assert response.status_code == 200
    assert response.json()["total_snapshots"] == 0
    assert response.json()["snapshots"] == []


@patch("backend.resource_discovery.boto3.client")
def test_snapshot_discovery_failure(mock_client):

    mock_client.side_effect = NoCredentialsError()

    response = client.get("/aws/resources/snapshots")

    assert response.status_code == 503
    assert response.json()["status"] == "error"
    assert response.json()["message"] == (
        "Unable to discover EBS snapshots"
    )


@patch("backend.resource_discovery.boto3.client")
def test_snapshot_pagination(mock_client):

    mock_client.return_value.get_paginator.return_value.paginate.return_value = [
        {"Snapshots": [sample_snapshot("snap-test001")]},
        {"Snapshots": [sample_snapshot("snap-test002")]},
        {"Snapshots": [sample_snapshot("snap-test003")]}
    ]

    response = client.get("/aws/resources/snapshots")

    assert response.status_code == 200
    assert response.json()["total_snapshots"] == 3

    assert [
        snapshot["snapshot_id"]
        for snapshot in response.json()["snapshots"]
    ] == ["snap-test001", "snap-test002", "snap-test003"]