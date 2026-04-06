#!/bin/bash
# DIRIME BACKUP PROTOCOL — backup.sh
# [P0][I1] — Run BEFORE touching anything else
# Time to implement: 30 minutes
# Risk if ignored: total project loss, not recoverable

set -e

SOVEREIGN_DB="${DIRIME_ROOT:-.}/IMV/data/sovereign.db"
BACKUP_DB="${DIRIME_ROOT:-.}/IMV/data/sovereign.db.backup"
BACKUP_LOG="${DIRIME_ROOT:-.}/MAINTENANCE/backup.log"
GDRIVE_REMOTE="gdrive:DIRIME/backups"

echo "=== DIRIME BACKUP PROTOCOL ==="
echo "Timestamp: $(date)"

# STEP 1: SQLite hot backup (zero-downtime)
echo "[1/4] Running sqlite3 hot backup..."
sqlite3 "$SOVEREIGN_DB" ".backup $BACKUP_DB"
echo "      OK: $BACKUP_DB created"

# STEP 2: Integrity check
echo "[2/4] Running integrity check..."
INTEGRITY=$(sqlite3 "$SOVEREIGN_DB" "PRAGMA integrity_check;")
if [ "$INTEGRITY" != "ok" ]; then
  echo "      FAIL: integrity check returned: $INTEGRITY"
  echo "      STOP: do not proceed with migration until DB is repaired"
  exit 1
fi
echo "      OK: integrity check passed"

# STEP 3: rclone to Google Drive (free 15GB)
echo "[3/4] Uploading to Google Drive..."
if command -v rclone &> /dev/null; then
  rclone copy "$BACKUP_DB" "$GDRIVE_REMOTE/"
  echo "      OK: uploaded to $GDRIVE_REMOTE"
else
  echo "      WARN: rclone not installed"
  echo "      Install: https://rclone.org/install/"
  echo "      Config:  rclone config → add Google Drive remote named 'gdrive'"
  echo "      MANUAL:  copy $BACKUP_DB to Google Drive manually now"
fi

# STEP 4: Log the backup
HASH=$(sha256sum "$SOVEREIGN_DB" | cut -d' ' -f1)
echo "$(date) | BACKUP_OK | sha256=$HASH | file=$SOVEREIGN_DB" >> "$BACKUP_LOG"
echo "[4/4] Logged: $BACKUP_LOG"

echo ""
echo "=== BACKUP COMPLETE ==="
echo "Proceed to: TASKS/MIGRATION.md — STEP_0_AUDIT"

# HOW TO HOOK THIS INTO GIT COMMITS:
# Add to .git/hooks/pre-commit:
#   #!/bin/bash
#   bash /path/to/DIRIME/MAINTENANCE/backup.sh
#   exit 0
