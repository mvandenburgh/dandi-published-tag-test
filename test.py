#!/usr/bin/env -S uv run

import boto3
import pytest
import subprocess
from datetime import datetime


def get_terraform_output(output_name):
    """Get Terraform output value"""
    try:
        result = subprocess.run(
            ["terraform", "output", "-raw", output_name],
            cwd="terraform",
            capture_output=True,
            text=True,
            check=True,
        )
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        print(f"Error getting Terraform output {output_name}: {e}")
        raise


@pytest.fixture(scope="session")
def admin_s3_client(bucket_name):
    """Create S3 client with admin credentials from current environment"""
    client = boto3.client("s3", region_name="us-east-2")
    yield client
    # Cleanup: Delete all objects in the test bucket after tests
    objects = client.list_objects_v2(Bucket=bucket_name)
    for obj in objects.get("Contents", []):
        client.delete_object(Bucket=bucket_name, Key=obj["Key"])


@pytest.fixture(scope="session")
def heroku_user_s3_client():
    """Create S3 client with dandi-api-heroku user credentials from Terraform outputs"""
    access_key_id = get_terraform_output("dandi_api_heroku_access_key_id")
    secret_access_key = get_terraform_output("dandi_api_heroku_secret_access_key")

    return boto3.client(
        "s3",
        aws_access_key_id=access_key_id,
        aws_secret_access_key=secret_access_key,
        region_name="us-east-2",
    )


@pytest.fixture(scope="session")
def bucket_name():
    """S3 bucket name for testing"""
    return "dandi-published-test"


def test_user_cannot_delete_published_object(
    admin_s3_client,
    heroku_user_s3_client,
    bucket_name,
):
    # Upload a test object with the "published" tag using admin credentials
    admin_s3_client.put_object(
        Bucket=bucket_name,
        Key="test-object-key",
        Body="test-content",
        Tagging="published=true",
    )

    # Attempt to delete the object using heroku user credentials
    with pytest.raises(heroku_user_s3_client.exceptions.ClientError) as exc_info:
        heroku_user_s3_client.delete_object(Bucket=bucket_name, Key="test-object-key")

    # Verify that the error is an AccessDenied error
    assert exc_info.value.response["Error"]["Code"] == "AccessDenied"

    # Clean up: Delete the test object using admin credentials
    admin_s3_client.delete_object(Bucket=bucket_name, Key="test-object-key")


def test_user_cannot_overwrite_published_object(
    admin_s3_client, heroku_user_s3_client, bucket_name
):
    test_object_key = "test-object-key"
    test_content = "test-content"

    # Upload a test object with the "published" tag using admin credentials
    admin_s3_client.put_object(
        Bucket=bucket_name,
        Key=test_object_key,
        Body=test_content,
        Tagging="published=true",
    )

    # Attempt to overwrite the object using heroku user credentials
    with pytest.raises(heroku_user_s3_client.exceptions.ClientError) as exc_info:
        heroku_user_s3_client.put_object(
            Bucket=bucket_name,
            Key=test_object_key,
            Body=test_content,
            Tagging="published=true",
        )

    # Verify that the error is an AccessDenied error
    assert exc_info.value.response["Error"]["Code"] == "AccessDenied"

    # Clean up: Delete the test object using admin credentials
    admin_s3_client.delete_object(Bucket=bucket_name, Key=test_object_key)
