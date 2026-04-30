#!/usr/bin/env bash
# Restore a Postgres backup from R2.
# Usage: ./restore_postgres.sh <backup-key>
# Example: ./restore_postgres.sh 20260430T020000Z.sql.gz
set -euo pipefail

BACKUP_KEY="${1:?Usage: $0 <backup-key>}"
LOCAL_FILE="/tmp/restore_${BACKUP_KEY}"

: "${DATABASE_URL:?DATABASE_URL is required}"
: "${R2_BUCKET_NAME:?R2_BUCKET_NAME is required}"
: "${R2_ENDPOINT_URL:?R2_ENDPOINT_URL is required}"
: "${R2_ACCESS_KEY_ID:?R2_ACCESS_KEY_ID is required}"
: "${R2_SECRET_ACCESS_KEY:?R2_SECRET_ACCESS_KEY is required}"

echo "[$(date -u)] Downloading backup: ${BACKUP_KEY}"

AWS_ACCESS_KEY_ID="${R2_ACCESS_KEY_ID}" \
AWS_SECRET_ACCESS_KEY="${R2_SECRET_ACCESS_KEY}" \
aws s3 cp \
  "s3://${R2_BUCKET_NAME}/backups/postgres/${BACKUP_KEY}" \
  "${LOCAL_FILE}" \
  --endpoint-url "${R2_ENDPOINT_URL}"

echo "[$(date -u)] Restoring to database..."
echo "WARNING: This will overwrite the current database. Press Ctrl+C within 5 seconds to abort."
sleep 5

gunzip -c "${LOCAL_FILE}" | psql "${DATABASE_URL}"
rm -f "${LOCAL_FILE}"
echo "[$(date -u)] Restore complete."
