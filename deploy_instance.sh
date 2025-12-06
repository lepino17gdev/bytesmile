#!/bin/bash
# 🦷 ByteSmile Multi-Instance Deployment Script
# Usage: ./deploy_instance.sh <clinic_name> <port>
# Example: ./deploy_instance.sh brightdental 8010
# Each instance runs independently with its own database & modules.

if [ "$#" -ne 2 ]; then
    echo "Usage: ./deploy_instance.sh <clinic_name> <port>"
    exit 1
fi

CLINIC_NAME=$1
PORT=$2
BASE_DIR="/opt/bytesmile"
TEMPLATE="${BASE_DIR}/template"
INSTANCE_DIR="${BASE_DIR}/${CLINIC_NAME}"
DB_NAME="bytesmile_${CLINIC_NAME}"

if [ -d "$INSTANCE_DIR" ]; then
    echo "⚠️ Instance '$CLINIC_NAME' already exists."
    exit 1
fi

echo "🧱 Deploying ByteSmile instance: ${CLINIC_NAME}"
cp -r "$TEMPLATE" "$INSTANCE_DIR"
sed -i "s/POSTGRES_DB=.*/POSTGRES_DB=${DB_NAME}/" "${INSTANCE_DIR}/.env"
sed -i "s/APP_PORT=.*/APP_PORT=${PORT}/" "${INSTANCE_DIR}/.env"
sed -i "s/container_name: bytesmile_backend/container_name: bytesmile_backend_${CLINIC_NAME}/" "${INSTANCE_DIR}/docker-compose.yml"
sed -i "s/container_name: bytesmile_db/container_name: bytesmile_db_${CLINIC_NAME}/" "${INSTANCE_DIR}/docker-compose.yml"
sed -i "s#./data/db:#./data/db_${CLINIC_NAME}:#" "${INSTANCE_DIR}/docker-compose.yml"
cd "${INSTANCE_DIR}"
chmod +x setup.sh
./setup.sh
echo "✅ ${CLINIC_NAME} deployed at port ${PORT}"
