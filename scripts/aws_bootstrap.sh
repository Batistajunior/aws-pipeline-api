#!/bin/bash

set -e

echo "Validando AWS CLI..."

aws sts get-caller-identity

echo "AWS CLI autenticado com sucesso."

echo "Criando pacote da Lambda..."

./scripts/package_lambda.sh

echo "Bootstrap concluído."