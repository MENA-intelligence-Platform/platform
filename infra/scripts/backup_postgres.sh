#!/usr/bin/env bash
# Daily Postgres → R2 backup with 30-day retention.
# Schedule via Railway cron or system cron: 0 2 * * * /app/infra/scripts/backup_postgres.sh
set -euo pipefail

TIMESTAMP=$(date -u +"%Y%m%dT%H%M%SZ")
BACKUP_FILE="/tmp/maghreb_insights_${TIMESTAMP}.sql.gz"
RETENTION_DAYS="${BACKUP_RETENTION_DAYS:-30}"

# Required env vars
: "${DATABASE_URL:?DATABASE_URL is required}"
: "${R2_BUCKET_NAME:?R2_BUCKET_NAME is required}"
: "${R2_ENDPOINT_URL:?R2_ENDPOINT_URL is required}"
: "${R2_ACCESS_KEY_ID:?R2_ACCESS_KEY_ID is required}"
: "${R2_SECRET_ACCESS_KEY:?R2_SECRET_ACCESS_KEY is required}"

echo "[$(date -u)] Starting backup → ${BACKUP_FILE}"

# Dump
pg_dump "${DATABASE_URL}" | gzip > "${BACKUP_FILE}"
SIZE=$(du -sh "${BACKUP_FILE}" | cut -f1)
echo "[$(date -u)] Dump complete — ${SIZE}"

# Upload to R2
AWS_ACCESS_KEY_ID="${R2_ACCESS_KEY_ID}" \
AWS_SECRET_ACCESS_KEY="${R2_SECRET_ACCESS_KEY}" \
aws s3 cp "${BACKUP_FILE}" \
  "s3://${R2_BUCKET_NAME}/backups/postgres/${TIMESTAMP}.sql.gz" \
  --endpoint-url "${R2_ENDPOINT_URL}" \
  --no-progress

echo "[$(date -u)] Uploaded to R2: backups/postgres/${TIMESTAMP}.sql.gz"

# Prune backups older than RETENTION_DAYS
CUTOFF=$(date -u -d "${RETENTION_DAYS} days ago" +"%Y-%m-%dT%H:%M:%SZ" 2>/dev/null \
  || date -u -v-"${RETENTION_DAYS}"d +"%Y-%m-%dT%H:%M:%SZ")  # macOS fallback

AWS_ACCESS_KEY_ID="${R2_ACCESS_KEY_ID}" \
AWS_SECRET_ACCESS_KEY="${R2_SECRET_ACCESS_KEY}" \
aws s3 ls "s3://${R2_BUCKET_NAME}/backups/postgres/" \
  --endpoint-url "${R2_ENDPOINT_URL}" | \
while read -r _date _time _size key; do
  FILE_DATE=$(echo "${key}" | grep -oP '^\d{8}T\d{6}Z' || true)
  if [[ -n "${FILE_DATE}" && "${FILE_DATE}" < "$(echo "${CUTOFF}" | tr -d -T:Z)" ]]; then
    echo "[$(date -u)] Pruning old backup: ${key}"
    AWS_ACCESS_KEY_ID="${R2_ACCESS_KEY_ID}" \
    AWS_SECRET_ACCESS_KEY="${R2_SECRET_ACCESS_KEY}" \
    aws s3 rm "s3://${R2_BUCKET_NAME}/backups/postgres/${key}" \
      --endpoint-url "${R2_ENDPOINT_URL}"
  fi
done

# Clean up local temp file
rm -f "${BACKUP_FILE}"
echo "[$(date -u)] Backup complete."
