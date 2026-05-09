# S3 to RDS with Glue Fallback

## Project Overview
This project demonstrates a fault-tolerant data ingestion pipeline using AWS services and Docker.

## Workflow
S3 → Python App → RDS
               ↓
           Glue Fallback

## Technologies Used
- AWS S3
- AWS RDS
- AWS Glue
- Docker
- Python
- Pandas
- SQLAlchemy

## Features
- Reads CSV file from S3
- Attempts to insert into RDS
- Automatically falls back to AWS Glue if RDS fails
- Dockerized application
