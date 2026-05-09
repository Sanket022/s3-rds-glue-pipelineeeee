import os
import boto3
import pandas as pd
from sqlalchemy import create_engine
from botocore.exceptions import ClientError

S3_BUCKET = os.getenv("S3_BUCKET")
S3_KEY = os.getenv("S3_KEY")

RDS_HOST = os.getenv("RDS_HOST")
RDS_USER = os.getenv("RDS_USER")
RDS_PASSWORD = os.getenv("RDS_PASSWORD")
RDS_DB = os.getenv("RDS_DB")
RDS_TABLE = os.getenv("RDS_TABLE")

GLUE_DB = os.getenv("GLUE_DB")
GLUE_TABLE = os.getenv("GLUE_TABLE")
GLUE_S3_PATH = os.getenv("GLUE_S3_PATH")

AWS_REGION = os.getenv("AWS_REGION", "ap-south-1")

s3 = boto3.client("s3")
glue = boto3.client("glue", region_name=AWS_REGION)

try:
    print("Reading CSV from S3...")

    obj = s3.get_object(Bucket=S3_BUCKET, Key=S3_KEY)

    df = pd.read_csv(obj['Body'])

    print(df)

    print("Connecting to RDS...")

    engine = create_engine(
        f"mysql+pymysql://{RDS_USER}:{RDS_PASSWORD}@{RDS_HOST}/{RDS_DB}"
    )

    df.to_sql(
        RDS_TABLE,
        con=engine,
        if_exists='replace',
        index=False
    )

    print("Data inserted into RDS successfully!")

except Exception as e:

    print(f"RDS failed: {e}")

    print("Falling back to Glue...")

    try:

        glue.create_table(
            DatabaseName=GLUE_DB,
            TableInput={
                'Name': GLUE_TABLE,
                'TableType': 'EXTERNAL_TABLE',
                'StorageDescriptor': {
                    'Columns': [
                        {'Name': 'id', 'Type': 'int'},
                        {'Name': 'name', 'Type': 'string'},
                        {'Name': 'department', 'Type': 'string'},
                        {'Name': 'salary', 'Type': 'int'}
                    ],
                    'Location': GLUE_S3_PATH,
                    'InputFormat':
                        'org.apache.hadoop.mapred.TextInputFormat',
                    'OutputFormat':
                        'org.apache.hadoop.hive.ql.io.HiveIgnoreKeyTextOutputFormat',
                    'SerdeInfo': {
                        'SerializationLibrary':
                            'org.apache.hadoop.hive.serde2.lazy.LazySimpleSerDe',
                        'Parameters': {
                            'field.delim': ','
                        }
                    }
                }
            }
        )

        print("Glue table created successfully!")

    except ClientError as glue_error:
        print(glue_error)
