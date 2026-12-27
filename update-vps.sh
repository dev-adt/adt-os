#!/usr/bin/env bash
# Cập nhật ADT-OS trên VPS: lấy mã mới (nếu cài bằng git), sao lưu, build lại, chạy lại. Bản mới không lên thì tự
# quay về image cũ. Cài bằng tệp zip thì chép đè mã mới vào thư mục này trước rồi chạy script.
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
[ -f .env ] || { echo "Chưa cài. Chạy install-vps.sh trước." >&2; exit 1; }
val() { sed -n "s/^$1=//p" .env | tail -1; }
NAME="$(val ADT_NAME)" PORT="$(val ADT_PORT)"
healthy() { for _ in $(seq 1 60); do curl -fsS -m 4 -o /dev/null "http://127.0.0.1:$PORT/health" 2>/dev/null && return 0; sleep 3; done; return 1; }

if [ -d .git ] && git remote get-url origin >/dev/null 2>&1; then git pull --ff-only; fi
docker tag "$NAME:latest" "$NAME:previous"
docker compose build
bash backup-vps.sh
docker compose up -d --no-build
if healthy; then echo "Đã cập nhật, đang chạy bản $(cat VERSION)."; exit 0; fi
docker logs --tail 40 "$NAME" >&2 || true
echo "Bản mới không lên, đang quay về image cũ." >&2
docker tag "$NAME:previous" "$NAME:latest"
docker compose up -d --no-build
healthy && echo "Đã quay về bản cũ." >&2
exit 1
