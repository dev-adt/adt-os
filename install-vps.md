# Cài ADT-OS trên VPS Linux (Docker)

## Cần chuẩn bị

- VPS Ubuntu hoặc Debian, đăng nhập được bằng `root`.
- RAM từ 2 GB (nên 4 GB), ổ đĩa trống từ 10 GB.
- Nên có một tên miền, ví dụ `adt.tencuaban.com`, với bản ghi **A** trỏ về IP của VPS. Nếu dùng Cloudflare, để **DNS only** khi cài.

> **Máy đang chạy sẵn một bản ADT-OS** (như VPS của `adt-os.edunow.today`): đừng cài đè. Bản mới có dữ liệu riêng, không tự lấy dữ liệu bản cũ. Muốn cài thêm một bản, dùng `--port 7778 --name adt-os-2`.

## Bước 1. Đưa mã nguồn lên VPS

Repo là private nên VPS cần được cấp quyền đọc. Chọn một trong hai cách.

**Cách A: git với deploy key** (nên dùng, về sau cập nhật bằng một lệnh)

1. Trên VPS, tạo khoá và in ra phần công khai:

   ```
   apt-get update && apt-get install -y git curl
   ssh-keygen -t ed25519 -f /root/.ssh/adt_os -N "" -C "adt-os vps"
   cat /root/.ssh/adt_os.pub
   ```

2. Trên GitHub, mở repo `adt-os`, vào **Settings > Deploy keys > Add deploy key**, dán dòng vừa in ra, **không** tích "Allow write access", bấm **Add key**.
3. Tải mã nguồn:

   ```
   GIT_SSH_COMMAND="ssh -i /root/.ssh/adt_os -o IdentitiesOnly=yes" git clone git@github.com:dev-adt/adt-os.git /opt/adt-os
   cd /opt/adt-os
   git config core.sshCommand "ssh -i /root/.ssh/adt_os -o IdentitiesOnly=yes"
   ```

   Lần đầu máy hỏi có tin `github.com` không, gõ `yes`.

**Cách B: tệp zip**

Trên GitHub bấm **Code > Download ZIP**, tải tệp `adt-os-main.zip` lên `/root` (bằng Files của aaPanel hoặc `scp`), rồi chạy:

```
apt-get update && apt-get install -y unzip curl
unzip -q /root/adt-os-main.zip -d /opt && mv /opt/adt-os-main /opt/adt-os
cd /opt/adt-os
```

## Bước 2. Cài

```
sudo bash install-vps.sh --domain adt.tencuaban.com
```

Script tự cài Docker nếu thiếu, tạo mật khẩu quản trị ngẫu nhiên, build và chạy. Lần đầu mất khoảng 5-15 phút.

| Tình huống | Lệnh |
|---|---|
| Có tên miền | `sudo bash install-vps.sh --domain adt.tencuaban.com` |
| Chưa có tên miền | `sudo bash install-vps.sh`, bấm Enter khi được hỏi. Cổng chỉ mở trong VPS, script in lệnh SSH để mở từ máy bạn. |
| Cổng 7777 đã có chương trình dùng | thêm `--port 7778` |
| Đã có một bản ADT-OS cài bằng bộ này | cài ở thư mục khác, thêm `--port 7778 --name adt-os-2` |
| Chỉ thử nhanh qua IP | `sudo bash install-vps.sh --public-http`. Mật khẩu đi qua mạng không mã hoá, đừng dùng lâu dài. |

**Về HTTPS:** nếu cổng 80 và 443 còn trống, script chạy kèm Caddy để tự cấp và tự gia hạn chứng chỉ. Bạn cần mở hai cổng này trong tường lửa của nhà cung cấp VPS. Nếu máy đã có web server, xem mục dưới.

## Máy đã có Nginx hoặc aaPanel

Script nhận ra cổng 80/443 đang bận và chỉ mở ADT-OS ở `127.0.0.1:7777`. Bạn gắn tên miền bằng web server có sẵn.

**aaPanel:** vào **Website > Add site** với tên miền, bật **SSL (Let's Encrypt)**, rồi thêm **Reverse proxy** tới `http://127.0.0.1:7777` và bật WebSocket.

**Nginx tự cấu hình:** thêm vào khối `server` của tên miền:

```
location / {
    proxy_pass http://127.0.0.1:7777;
    proxy_http_version 1.1;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection "upgrade";
    proxy_read_timeout 3600s;
    client_max_body_size 200m;
}
```

## Bước 3. Đăng nhập lần đầu

1. Xem mật khẩu: `grep PASSWORD /opt/adt-os/.env`
2. Mở `https://adt.tencuaban.com`, đăng nhập bằng `admin` và mật khẩu đó.
3. Làm theo màn hình thiết lập, kết nối tài khoản Claude hoặc ChatGPT.
4. Vào **Account** bật xác thực 2 lớp.

Đổi mật khẩu quản trị: sửa `JAVIS_ADMIN_PASSWORD` trong `.env` rồi chạy lại `sudo bash install-vps.sh`.

## Dùng hằng ngày

Chạy trong `/opt/adt-os`:

| Việc | Lệnh |
|---|---|
| Xem trạng thái | `docker compose ps` |
| Xem log | `docker logs --tail 100 adt-os` |
| Dừng, chạy lại | `docker compose stop`, `docker compose start` |
| Cập nhật | `bash update-vps.sh` |
| Sao lưu | `bash backup-vps.sh` |
| Khôi phục | `bash backup-vps.sh restore backups/<tên tệp>.tgz` |

- **Cập nhật:** `update-vps.sh` lấy mã mới từ repo, build, sao lưu dữ liệu rồi mới chạy bản mới. Bản mới không lên được thì tự quay về bản cũ. Nếu cài bằng zip, chép đè mã mới vào thư mục trước khi chạy. Nút cập nhật trong ứng dụng không dùng cho bản này.
- **Sao lưu:** ứng dụng dừng trong lúc nén. Tệp nằm trong `backups/` và chứa phiên đăng nhập AI, hãy chép một bản về nơi an toàn.
- **Khôi phục** ghi đè toàn bộ dữ liệu đang có.

> **Đừng chạy `docker compose down -v`.** Tuỳ chọn `-v` xoá sạch dữ liệu.

## Khi gặp lỗi

| Hiện tượng | Cách xử lý |
|---|---|
| `Permission denied (publickey)` khi clone | Deploy key chưa thêm vào đúng repo, hoặc thiếu `GIT_SSH_COMMAND` như ở bước 1. |
| Build dừng giữa chừng | Xem dung lượng bằng `df -h`. VPS 1-2 GB RAM nên thêm swap rồi chạy lại script. |
| Tên miền không mở được | Kiểm tra bản ghi A, cổng 80/443 trên tường lửa, rồi `docker logs adt-os-caddy`. |
| Trang mở được nhưng chat không trả lời | Web server chưa bật WebSocket, hoặc chưa kết nối tài khoản AI trong **Models**. |
| Mất mã xác thực 2 lớp | Đặt `JAVIS_RESET_2FA=1` trong `.env`, chạy `docker compose up -d`, đăng nhập, rồi xoá dòng đó và chạy lại lệnh. |
