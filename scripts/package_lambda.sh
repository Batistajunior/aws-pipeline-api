#!/bin/bash

set -e

echo "Criando pacote Lambda..."

mkdir -p build/lambda
rm -rf build/lambda/*
rm -f build/lambda_function.zip

cp app/api/lambda_handler.py build/lambda/lambda_handler.py

cd build/lambda
zip -r ../lambda_function.zip .

cd ../..

echo "Pacote criado em build/lambda_function.zip"