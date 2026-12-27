#!/usr/bin/env bash
# Sao lưu toàn bộ dữ liệu ADT-OS vào backups/. App dừng trong lúc nén để dữ liệu không bị ghi dở.
# Tệp sao lưu chứa mật khẩu băm và phiên đăng nhập AI: cất kỹ, đừng đưa lên GitHub.
#   bash backup-vps.sh                      sao lưu
#   bash backup-vps.sh restore <tệp.tgz>    khôi phục, GHI ĐÈ dữ liệu đang có
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
NAME="$(sed -n 's/^ADT_NAME=//p' .env | tail -1)"
MOUNTS=(-v "${NAME}_data:/v/data" -v "${NAME}_brains:/v/brains" -v "${NAME}_claude-auth:/v/claude-auth" -v "${NAME}_codex-auth:/v/codex-auth")
umask 077
mkdir -p backups
run() { docker run --rm -u 0 --entrypoint sh "${MOUNTS[@]}" -v "$PWD/backups:/b" "$NAME:latest" -c "$1"; }
trap 'docker start "$NAME" >/dev/null' EXIT
if [ "${1:-}" = restore ]; then
  [ -f "${2:-}" ] || { trap - EXIT; echo "Không thấy tệp: ${2:-}" >&2; exit 1; }
  cp "$2" backups/.restore.tgz
  tar -tzf backups/.restore.tgz >/dev/null
  docker stop "$NAME" >/dev/null
  run 'find /v -mindepth 2 -delete && tar -xzf /b/.restore.tgz -C /v'
  rm -f backups/.restore.tgz
  echo "Đã khôi phục từ $2"
else
  FILE="$NAME-$(date +%Y%m%d-%H%M%S).tgz"
  docker stop "$NAME" >/dev/null
  run "tar -czf /b/$FILE -C /v ."
  echo "Đã sao lưu: $PWD/backups/$FILE"
fi
