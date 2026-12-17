#!/usr/bin/env bash
# Copies the SQLite database with a timestamp before any migration or seed change.
# Usage: scripts/backup_db.sh [path-to-db]
# Default path matches backend/app/core/db.py: $DATABASE_URL (sqlite:///…) if set, else data/ripple.db.
set -eu
DEFAULT_DB="data/ripple.db"
if [ -n "${DATABASE_URL:-}" ]; then DEFAULT_DB="${DATABASE_URL#sqlite:///}"; fi
DB="${1:-$DEFAULT_DB}"
[ -f "$DB" ] || { echo "No database at $DB. Pass the path as the first argument."; exit 1; }
mkdir -p backups
OUT="backups/$(basename "$DB" .db)_$(date +%Y%m%d_%H%M%S).db"
if command -v sqlite3 >/dev/null; then sqlite3 "$DB" ".backup '$OUT'"; else cp "$DB" "$OUT"; fi
echo "Backed up $DB -> $OUT"
echo "Restore: stop the app, then cp \"$OUT\" \"$DB\""
grep -qx 'backups/' .gitignore 2>/dev/null || echo "Note: add 'backups/' to .gitignore so backups are never committed."
