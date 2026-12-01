import boto3

# Configuration (defaults for 'weed mini')
ACCESS_KEY = 'admin'
SECRET_KEY = 'secret'
ENDPOINT_URL = 'http://localhost:8333'  # Default SeaweedFS S3 port

# Initialize the S3 client
s3 = boto3.client(
    's3',
    aws_access_key_id=ACCESS_KEY,
    aws_secret_access_key=SECRET_KEY,
    endpoint_url=ENDPOINT_URL
)

response = s3.list_buckets()
for bucket in response['Buckets']:
    print(f'Bucket Name: {bucket["Name"]}')

bucket_name = 'my-bucket'

# Create a paginator for list_objects_v2
paginator = s3.get_paginator('list_objects_v2')

# Use paginate() to get all objects
for page in paginator.paginate(Bucket=bucket_name):
    if 'Contents' in page:
        for obj in page['Contents']:
            print(obj['Key'])
