# Pengganti langkah "Buckets - my-bucket - upload" di Admin UI SeaweedFS.
# weed mini membuat my-bucket otomatis lewat env S3_BUCKET; di sini dibuat manual.
import os
import sys
import boto3

s3 = boto3.client(
    's3',
    aws_access_key_id='admin',
    aws_secret_access_key='secret',
    endpoint_url='http://localhost:8333',
    region_name='us-east-1',
)

bucket_name = 'my-bucket'
resources_dir = sys.argv[1] if len(sys.argv) > 1 else '../resources'

existing = [b['Name'] for b in s3.list_buckets()['Buckets']]
if bucket_name not in existing:
    s3.create_bucket(Bucket=bucket_name)
    print(f'Bucket {bucket_name} dibuat')

for name in sorted(os.listdir(resources_dir)):
    path = os.path.join(resources_dir, name)
    if os.path.isfile(path):
        s3.upload_file(path, bucket_name, name)
        print(f'upload: {name} ({os.path.getsize(path)} B)')
