# Serasa Data Platform - AWS Data Product

Projeto prático de Engenharia de Dados inspirado em uma vaga de Engenheiro de Dados com foco em Data Platform, Data Products, AWS, Airflow/MWAA, S3, Athena, Glue, DynamoDB, Lambda e API Gateway.

## Objetivo

Construir um Data Product financeiro na AWS usando uma API pública real de câmbio, com arquitetura em camadas Bronze, Silver e Gold, catálogo no AWS Glue, consulta analítica via Athena e exposição operacional via API.

## Arquitetura implementada

```text
Frankfurter API
   ↓
Python Ingestion
   ↓
S3 Bronze - JSON
   ↓
Python/Pandas/PyArrow
   ↓
S3 Silver - Parquet
   ↓
S3 Gold - Parquet
   ↓
AWS Glue Catalog
   ↓
Amazon Athena
   ↓
Amazon DynamoDB
   ↓
AWS Lambda
   ↓
Amazon API Gateway