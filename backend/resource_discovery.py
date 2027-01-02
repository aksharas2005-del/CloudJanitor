import boto3

from backend.aws_connection import AWS_REGION


def discover_ec2_instances():
    ec2 = boto3.client("ec2", region_name=AWS_REGION)

    instances = []

    paginator = ec2.get_paginator("describe_instances")

    for page in paginator.paginate():
        for reservation in page["Reservations"]:
            for instance in reservation["Instances"]:
                instances.append({
                    "instance_id": instance["InstanceId"],
                    "instance_type": instance["InstanceType"],
                    "state": instance["State"]["Name"],
                    "availability_zone": instance["Placement"]["AvailabilityZone"]
                })

    return {
        "region": AWS_REGION,
        "resource_type": "EC2",
        "total_instances": len(instances),
        "instances": instances
    }


def discover_ebs_volumes():
    ec2 = boto3.client("ec2", region_name=AWS_REGION)

    volumes = []

    paginator = ec2.get_paginator("describe_volumes")

    for page in paginator.paginate():
        for volume in page["Volumes"]:
            volumes.append({
                "volume_id": volume["VolumeId"],
                "volume_type": volume["VolumeType"],
                "size_gib": volume["Size"],
                "state": volume["State"],
                "availability_zone": volume["AvailabilityZone"],
                "encrypted": volume["Encrypted"],
                "attached_instances": [
                    attachment["InstanceId"]
                    for attachment in volume["Attachments"]
                ]
            })

    return {
        "region": AWS_REGION,
        "resource_type": "EBS",
        "total_volumes": len(volumes),
        "volumes": volumes
    }


def discover_ebs_snapshots():
    ec2 = boto3.client("ec2", region_name=AWS_REGION)

    snapshots = []

    paginator = ec2.get_paginator("describe_snapshots")

    for page in paginator.paginate(OwnerIds=["self"]):
        for snapshot in page["Snapshots"]:
            snapshots.append({
                "snapshot_id": snapshot["SnapshotId"],
                "volume_id": snapshot.get("VolumeId"),
                "volume_size_gib": snapshot["VolumeSize"],
                "state": snapshot["State"],
                "start_time": snapshot["StartTime"].isoformat(),
                "encrypted": snapshot["Encrypted"],
                "description": snapshot.get("Description", "")
            })

    return {
        "region": AWS_REGION,
        "resource_type": "EBS_SNAPSHOT",
        "total_snapshots": len(snapshots),
        "snapshots": snapshots
    }