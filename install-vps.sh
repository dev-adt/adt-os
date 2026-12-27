#!/usr/bin/env bash
# Cài ADT-OS lên VPS Linux bằng Docker, từ mã nguồn trong thư mục này. Hướng dẫn: install-vps.md
#
#   sudo bash install-vps.sh                             # hỏi tên miền rồi cài
#   sudo bash install-vps.sh --domain adt.tencuaban.com  # có tên miền, không hỏi
#   sudo bash install-vps.sh --port 7778 --name adt-os-2 # đổi cổng, tên (máy đã có bản khác)
#   sudo bash install-vps.sh --public-http               # không tên miền, mở http://IP:cổng ra Internet (không mã hoá)
#
# Chạy lại được: .env cũ (và mật khẩu trong đó) được giữ nguyên, tuỳ chọn chỉ có tác dụng ở lần đầu.
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"

DOMAIN="" ; PORT=7777 ; NAME=adt-os ; BIND=127.0.0.1 ; ASK=1
die() { echo "LỖI: $*" >&2; exit 1; }
while [ $# -gt 0 ]; do
  case "$1" in
    --domain) DOMAIN="${2:-}"; ASK=0; shift 2 || die "--domain cần một tên miền" ;;
    --port) PORT="${2:-}"; shift 2 || die "--port cần một số" ;;
    --name) NAME="${2:-}"; shift 2 || die "--name cần một tên" ;;
    --public-http) BIND=0.0.0.0; ASK=0; shift ;;
    *) die "không hiểu tuỳ chọn $1" ;;
  esac
done
[[ "$PORT" =~ ^[0-9]+$ ]] || die "cổng không hợp lệ: $PORT"
[[ "$NAME" =~ ^[a-z0-9][a-z0-9_-]*$ ]] || die "tên chỉ gồm chữ thường, số, gạch ngang: $NAME"
[ "$(id -u)" = 0 ] || die "cần quyền root, chạy: sudo bash install-vps.sh"

# Cổng này đã có ai dùng chưa: chương trình đang nghe (đọc từ kernel), hoặc container Docker khác đã mở nó.
busy() {
  { cat /proc/net/tcp /proc/net/tcp6 2>/dev/null || true; } | grep -i "$(printf ':%04X [0-9A-F]*:0000 0A ' "$1")" >/dev/null ||
    docker ps --format '{{.Ports}}' | grep -E "[:,]$1->" >/dev/null
}

if ! command -v docker >/dev/null; then
  echo "==> Chưa có Docker, đang cài từ get.docker.com"
  command -v curl >/dev/null || { apt-get update -q && apt-get install -y -q curl; }
  curl -fsSL https://get.docker.com | sh
fi
docker info >/dev/null 2>&1 || die "Docker chưa chạy, thử: systemctl start docker"
docker compose version >/dev/null 2>&1 || die "thiếu Docker Compose v2, cài gói docker-compose-plugin rồi chạy lại"

if [ -f .env ] && grep -q '^ADT_NAME=' .env; then
  echo "==> Dùng lại .env đã có"
else
  [ ! -f .env ] || die "đã có tệp .env nhưng không phải do script này tạo. Đổi tên tệp đó rồi chạy lại."
  if [ "$ASK" = 1 ] && [ -t 0 ]; then
    read -rp "Tên miền đã trỏ về VPS này (Enter để bỏ qua): " DOMAIN
  fi
  DOMAIN="${DOMAIN#http://}"; DOMAIN="${DOMAIN#https://}"; DOMAIN="${DOMAIN%%/*}"
  [ -z "$DOMAIN" ] || [[ "$DOMAIN" =~ ^[A-Za-z0-9]([A-Za-z0-9-]*\.)+[A-Za-z0-9-]+$ ]] || die "tên miền không hợp lệ: $DOMAIN"
  busy "$PORT" && die "cổng $PORT đang có chương trình khác dùng. Chạy lại với --port 7778 (và --name khác nếu đã có một bản ADT-OS)."
  PROFILES=""
  if [ -n "$DOMAIN" ]; then
    BIND=127.0.0.1
    if busy 80 || busy 443; then
      echo "==> Cổng 80/443 đã có web server khác: bỏ qua Caddy, bạn sẽ gắn tên miền bằng web server đó."
    else
      PROFILES=https
    fi
  fi
  umask 077
  cat > .env <<ENV
ADT_NAME=$NAME
ADT_PORT=$PORT
ADT_BIND=$BIND
ADT_DOMAIN=$DOMAIN
COMPOSE_PROFILES=$PROFILES
JAVIS_ADMIN_USER=admin
JAVIS_ADMIN_PASSWORD=$(od -An -N12 -tx1 /dev/urandom | tr -d ' \n')
ENV
fi
val() { sed -n "s/^$1=//p" .env | tail -1; }
NAME="$(val ADT_NAME)" PORT="$(val ADT_PORT)" BIND="$(val ADT_BIND)" DOMAIN="$(val ADT_DOMAIN)"

echo "==> Build và chạy (lần đầu mất khoảng 5-15 phút)"
docker compose up -d --build
echo "==> Chờ ADT-OS trả lời"
for i in $(seq 1 60); do
  curl -fsS -m 4 -o /dev/null "http://127.0.0.1:$PORT/health" 2>/dev/null && break
  [ "$i" -lt 60 ] || die "sau 3 phút vẫn chưa lên. Xem lỗi: docker logs --tail 100 $NAME"
  sleep 3
done

echo
echo "ADT-OS đã chạy."
if [ -n "$DOMAIN" ] && [ "$(val COMPOSE_PROFILES)" = https ]; then
  echo "  Địa chỉ:   https://$DOMAIN  (chứng chỉ cấp ở lần mở đầu tiên, tên miền phải trỏ đúng về VPS)"
elif [ -n "$DOMAIN" ]; then
  echo "  Địa chỉ:   https://$DOMAIN, sau khi trỏ web server của bạn tới http://127.0.0.1:$PORT"
  echo "             (xem mục 'Máy đã có Nginx hoặc aaPanel' trong install-vps.md)"
elif [ "$BIND" = 0.0.0.0 ]; then
  echo "  Địa chỉ:   http://<IP của VPS>:$PORT  (không mã hoá, chỉ nên dùng để thử)"
else
  echo "  Chưa có tên miền nên chỉ mở trong VPS. Từ máy bạn chạy:"
  echo "             ssh -L 7777:127.0.0.1:$PORT root@<IP của VPS>   rồi mở http://localhost:7777"
fi
echo "  Tài khoản: $(val JAVIS_ADMIN_USER)"
echo "  Mật khẩu:  trong tệp $(pwd)/.env, xem bằng: grep PASSWORD $(pwd)/.env"
echo "  Đăng nhập xong hãy bật xác thực 2 lớp. Muốn đổi mật khẩu thì sửa trong .env rồi chạy lại script này."
