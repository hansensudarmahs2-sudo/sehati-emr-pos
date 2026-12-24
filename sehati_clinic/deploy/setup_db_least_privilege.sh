#!/usr/bin/env bash
# S3 — Terapkan least-privilege DB user (sehati_app) + audit_log immutability.
# Dijalankan di Mini PC dari /srv/sehati:
#   bash deploy/setup_db_least_privilege.sh
#
# Idempoten: aman dijalankan ulang setelah migrasi Alembic menambah tabel baru.
# Tidak mencetak password ke stdout.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

envval() { grep -E "^$1=" .env 2>/dev/null | head -1 | cut -d= -f2- | sed 's/[[:space:]]*#.*$//' | tr -d "\"'" || true; }

DB_NAME="$(envval DB_NAME)"; DB_NAME="${DB_NAME:-db_sehati}"
APP_USER="${SEHATI_APP_DB_USER:-sehati_app}"
APP_PASS="${SEHATI_APP_DB_PASSWORD:-}"

if [ -z "$APP_PASS" ]; then
  # Jika DB_USER sudah sehati_app, gunakan DB_PASSWORD dari .env agar idempoten
  CUR_USER="$(envval DB_USER)"
  if [ "$CUR_USER" = "$APP_USER" ]; then
    APP_PASS="$(envval DB_PASSWORD)"
  fi
fi

if [ -z "$APP_PASS" ]; then
  echo "ERROR: set SEHATI_APP_DB_PASSWORD atau pastikan DB_USER=$APP_USER di .env" >&2
  exit 1
fi

echo "[S3] Menyiapkan user MySQL '$APP_USER'@'%' dengan hak minimal pada '$DB_NAME' ..."

# 1. Buat user & reset hak aksesnya
docker compose exec -T sehati-db sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -uroot' <<SQL
CREATE USER IF NOT EXISTS '${APP_USER}'@'%' IDENTIFIED BY '${APP_PASS}';
ALTER USER '${APP_USER}'@'%' IDENTIFIED BY '${APP_PASS}';
REVOKE ALL PRIVILEGES, GRANT OPTION FROM '${APP_USER}'@'%';
FLUSH PRIVILEGES;
SQL

# 2. Ambil semua tabel di db_sehati dan bangun GRANT per tabel
#    - audit_log : HANYA SELECT, INSERT (immutable: tidak bisa UPDATE/DELETE/DROP)
#    - tabel lain: SELECT, INSERT, UPDATE, DELETE (tanpa DROP/ALTER/CREATE/TRUNCATE)
TABLES="$(docker compose exec -T sehati-db sh -c \
  "MYSQL_PWD=\"\$MYSQL_ROOT_PASSWORD\" mysql -N -B -uroot -e \"SELECT table_name FROM information_schema.tables WHERE table_schema='${DB_NAME}' AND table_type='BASE TABLE' ORDER BY table_name;\"")"

GRANT_SQL=""
COUNT_OP=0
for tbl in $TABLES; do
  tbl="${tbl//$'\r'/}"
  [ -z "$tbl" ] && continue
  if [ "$tbl" = "audit_log" ]; then
    GRANT_SQL+="GRANT SELECT, INSERT ON \`${DB_NAME}\`.\`audit_log\` TO '${APP_USER}'@'%';"$'\n'
  else
    GRANT_SQL+="GRANT SELECT, INSERT, UPDATE, DELETE ON \`${DB_NAME}\`.\`${tbl}\` TO '${APP_USER}'@'%';"$'\n'
    COUNT_OP=$((COUNT_OP + 1))
  fi
done
GRANT_SQL+="FLUSH PRIVILEGES;"$'\n'

printf "%s" "$GRANT_SQL" | docker compose exec -T sehati-db sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -uroot'
echo "[S3] Hak akses diterapkan: audit_log (SELECT, INSERT) + ${COUNT_OP} tabel operasional (SELECT, INSERT, UPDATE, DELETE)."

# 3. Verifikasi DUA ARAH sebagai sehati_app
echo "[S3] Verifikasi dua arah sebagai '${APP_USER}' ..."
docker compose exec -T -e TEST_PW="$APP_PASS" -e TEST_USER="$APP_USER" -e TEST_DB="$DB_NAME" sehati-db sh -c '
set -e
MYSQL_PWD="$TEST_PW" mysql -u"$TEST_USER" "$TEST_DB" -e "SELECT COUNT(*) AS audit_rows FROM audit_log;" >/dev/null
echo "  [OK] SELECT audit_log diizinkan"

if MYSQL_PWD="$TEST_PW" mysql -u"$TEST_USER" "$TEST_DB" -e "DELETE FROM audit_log WHERE id_audit = -1;" 2>/dev/null; then
  echo "  [GAGAL] DELETE audit_log seharusnya DITOLAK!" >&2; exit 1
else
  echo "  [OK] DELETE audit_log DITOLAK MySQL"
fi

if MYSQL_PWD="$TEST_PW" mysql -u"$TEST_USER" "$TEST_DB" -e "UPDATE audit_log SET aksi=\"X\" WHERE id_audit = -1;" 2>/dev/null; then
  echo "  [GAGAL] UPDATE audit_log seharusnya DITOLAK!" >&2; exit 1
else
  echo "  [OK] UPDATE audit_log DITOLAK MySQL"
fi

if MYSQL_PWD="$TEST_PW" mysql -u"$TEST_USER" "$TEST_DB" -e "DROP TABLE audit_log;" 2>/dev/null; then
  echo "  [GAGAL] DROP TABLE seharusnya DITOLAK!" >&2; exit 1
else
  echo "  [OK] DROP TABLE DITOLAK MySQL"
fi
'
echo "[S3] Selesai & terverifikasi."
