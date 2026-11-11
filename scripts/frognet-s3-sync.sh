#!/usr/bin/env bash
# ==============================================================================
# FrogNet-Pi Nightly S3 Backup & Storage Pruning Script
# Target S3 Remote/Bucket: s3-remote:frognet-archive (configurable via env)
# ==============================================================================
set -eo pipefail

BUCKET="${FROGNET_S3_BUCKET:-frognet-archive}"
REMOTE_NAME="${FROGNET_S3_REMOTE:-s3-remote}"
REMOTE="${REMOTE_NAME}:${BUCKET}"
KEEP_DAYS="${FROGNET_LOCAL_RETENTION_DAYS:-7}"
DATE_TAG=$(date +%F)
LOG_TAG="frognet-s3-sync"

BIRDNET_DIR="${HOME}/BirdNET-Pi"
SONGS_DIR="${HOME}/BirdSongs/Extracted"
DB_PATH="${BIRDNET_DIR}/scripts/frogs.db"
if [[ ! -f "${DB_PATH}" && -f "${BIRDNET_DIR}/scripts/birds.db" ]]; then
  DB_PATH="${BIRDNET_DIR}/scripts/birds.db"
fi

log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] [${LOG_TAG}] $*"
}

log "=== Starting S3 Backup & Sync to ${REMOTE} ==="

# 1. Safe SQLite Online Backup & Config
log "Step 1: Snapshotting SQLite database (${DB_PATH}) & configs..."
if [[ -f "${DB_PATH}" ]]; then
    TMP_DB="/tmp/frogs_backup_$$.db"
    sqlite3 "${DB_PATH}" ".backup '${TMP_DB}'"
    gzip -c "${TMP_DB}" > "${TMP_DB}.gz"
    rclone copyto "${TMP_DB}.gz" "${REMOTE}/database/frogs_${DATE_TAG}.db.gz"
    rclone copyto "${TMP_DB}.gz" "${REMOTE}/database/frogs_latest.db.gz"
    rm -f "${TMP_DB}" "${TMP_DB}.gz"
fi

# Backup config files
rclone copy "${BIRDNET_DIR}/birdnet.conf" "${REMOTE}/config/" 2>/dev/null || true
rclone copy /etc/birdnet/birdnet.conf "${REMOTE}/config/" 2>/dev/null || true
for f in "${BIRDNET_DIR}"/*species_list.txt "${BIRDNET_DIR}/apprise.txt" "${BIRDNET_DIR}/body.txt"; do
    [ -f "$f" ] && rclone copy "$f" "${REMOTE}/config/" || true
done
log "Database and configurations backed up to S3 successfully."

# 2. Copy local day folders to S3 one folder at a time (throttled to protect Wi-Fi firmware, preserves pruned folders on S3)
log "Step 2: Copying ${SONGS_DIR}/By_Date day folders to S3..."
for dir_path in "${SONGS_DIR}"/By_Date/*; do
    [ -d "$dir_path" ] || continue
    dir_name=$(basename "$dir_path")
    rclone copy "$dir_path" "${REMOTE}/recordings/By_Date/${dir_name}/" \
        --transfers 2 \
        --checkers 2 \
        --bwlimit 6M \
        --buffer-size 4M \
        --log-level NOTICE
done
log "Copy to S3 completed."

# 3. Prune local folders older than KEEP_DAYS (safely verified against S3)
log "Step 3: Checking for local folders older than ${KEEP_DAYS} days to prune..."
CUTOFF_SEC=$(date -d "${KEEP_DAYS} days ago" +%s)
PRUNED_COUNT=0
FREED_BYTES=0

for dir_path in "${SONGS_DIR}"/By_Date/*; do
    [ -d "$dir_path" ] || continue
    dir_name=$(basename "$dir_path")

    # Check if directory name matches YYYY-MM-DD
    if [[ "$dir_name" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}$ ]]; then
        dir_sec=$(date -d "$dir_name" +%s 2>/dev/null || echo "9999999999")
        if [ "$dir_sec" -lt "$CUTOFF_SEC" ]; then
            if rclone check "$dir_path" "${REMOTE}/recordings/By_Date/${dir_name}/" --one-way --checkers 2 &>/dev/null; then
                dir_sz=$(du -sb "$dir_path" | cut -f1)
                log "Verified on S3. Pruning local folder: ${dir_name} ($(du -sh "$dir_path" | cut -f1))"
                rm -rf "$dir_path"
                PRUNED_COUNT=$((PRUNED_COUNT + 1))
                FREED_BYTES=$((FREED_BYTES + dir_sz))
            else
                log "WARNING: Verification failed for ${dir_name}; skipping local deletion."
            fi
        fi
    fi
done

FREED_MB=$((FREED_BYTES / 1048576))
log "=== Backup & Prune complete: Pruned ${PRUNED_COUNT} old day folders (${FREED_MB} MB freed) ==="
