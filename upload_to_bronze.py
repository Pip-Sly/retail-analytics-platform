import os
import boto3
from dotenv import load_dotenv

# Load credentials from .env file
load_dotenv()

# Connect to S3 using your credentials
s3 = boto3.client(
    "s3",
    aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
    aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
    region_name=os.getenv("AWS_REGION")
)

bucket_name = os.getenv("S3_BRONZE_BUCKET")
local_data_folder = "data"

# Loop through every CSV file in the data folder and upload it
for filename in os.listdir(local_data_folder):
    if filename.endswith(".csv"):
        local_path = os.path.join(local_data_folder, filename)
        # Organize each table into its own "folder" in S3 (good practice for Athena later)
        table_name = filename.replace("olist_", "").replace("_dataset.csv", "").replace(".csv", "")
        s3_key = f"{table_name}/{filename}"

        print(f"Uploading {filename} -> s3://{bucket_name}/{s3_key}")
        s3.upload_file(local_path, bucket_name, s3_key)

print("\n✅ All files uploaded to Bronze layer!")