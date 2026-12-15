#!/usr/bin/env bash
# Salt okunur kontrol: dq.alert_settings.smtp_pass kolonunda dolu değer var mı?
# Değerleri yazdırmaz; yalnızca satır sayısını bildirir. Dolu ise 1 ile çıkar.
# Parola dosyası PW_FILE ile verilir (kodda parola yok). Örnek:
#   PW_FILE=/root/yedekler/apache-ortak-mysql.pw bash scripts/kontrol_smtp_pass.sh
set -euo pipefail

PW_FILE="${PW_FILE:?PW_FILE (parola dosyası yolu) gerekli}"
NETWORK="${NETWORK:-ortak-db}"
MYSQL_HOST="${MYSQL_HOST:-mysql-ortak}"
MYSQL_USER="${MYSQL_USER:-apache}"

# MYSQL_PWD yalnızca ortama aktarılır (-e MYSQL_PWD); komut satırında görünmez.
export MYSQL_PWD="$(cat "$PW_FILE")"

SAYI="$(docker run --rm -i --network "$NETWORK" -e MYSQL_PWD mysql:8.0 \
  mysql -h "$MYSQL_HOST" -u "$MYSQL_USER" -N -B -e \
  "SELECT COUNT(*) FROM dq.alert_settings WHERE smtp_pass IS NOT NULL AND smtp_pass <> ''")"

echo "dq.alert_settings: dolu smtp_pass satır sayısı = ${SAYI}"
if [ "$SAYI" != "0" ]; then
  echo "UYARI: smtp_pass dolu. sensitive_exclude muafiyetini gözden geçirin." >&2
  exit 1
fi
