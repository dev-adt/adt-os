# Cài ADT-OS trên máy tính Windows

Có hai cách. Chọn **một**, vì cả hai dùng chung cổng 7777.

| | Cách 1: cài trực tiếp | Cách 2: Docker Desktop |
|---|---|---|
| Phù hợp | Đa số người dùng | Đã quen dùng Docker |
| Cần cài trước | Không, script tự cài Python và Node.js | Docker Desktop |
| Mở và điều khiển ứng dụng trên máy | Có | Không, vì chạy trong container |
| Tự chạy khi bật máy | Có | Khi Docker Desktop chạy |

Yêu cầu: Windows 10 hoặc 11 bản 64-bit, RAM từ 4 GB (cách 2 nên có 8 GB), ổ đĩa trống từ 10 GB, có Internet.

## Bước 1. Tải mã nguồn về máy

Repo là private nên phải đăng nhập tài khoản GitHub có quyền vào repo. Muốn cấp quyền cho người khác: mở repo, vào **Settings > Collaborators > Add people**.

**Cách A: tệp zip** (đơn giản nhất)

1. Đăng nhập GitHub, mở `https://github.com/dev-adt/adt-os`, bấm **Code > Download ZIP**.
2. Bấm chuột phải vào tệp zip, chọn **Properties**, tích **Unblock** nếu có, bấm **OK**.
3. Giải nén rồi đổi tên thư mục thành `C:\adt-os`.

**Cách B: git** (về sau cập nhật bằng một cú bấm)

1. Cài [Git for Windows](https://git-scm.com/download/win).
2. Mở PowerShell và chạy lệnh dưới. Cửa sổ đăng nhập GitHub sẽ hiện ra ở lần đầu.

   ```
   git clone https://github.com/dev-adt/adt-os.git C:\adt-os
   ```

Đặt ở `C:\adt-os`. Tránh thư mục OneDrive, `Program Files` và đường dẫn có dấu tiếng Việt.

## Cách 1. Cài trực tiếp

1. Mở `C:\adt-os`, bấm đúp **`CAI-DAT-WINDOWS.bat`**.
2. Nếu Windows hiện "Windows protected your PC", bấm **More info > Run anyway**. Nếu Windows hỏi quyền cài Python hoặc Node.js, bấm **Yes**.
3. Chờ khoảng 5-15 phút. Xong thì ADT-OS tự mở. Nếu không, vào `http://localhost:7777`.
4. Làm theo màn hình thiết lập, rồi kết nối tài khoản Claude hoặc ChatGPT.

ADT-OS chỉ mở trong chính máy này. Bộ cài bật sẵn **tự chạy khi đăng nhập Windows** và một tác vụ tự bật lại ứng dụng khi nó bị treo.

| Việc | Tệp cần bấm đúp, hoặc lệnh |
|---|---|
| Mở ADT-OS | `MO-ADT-OS.bat` |
| Tắt ADT-OS | `stop-javis.bat` |
| Cập nhật | `CAP-NHAT-WINDOWS.bat` |
| Quên mật khẩu | `reset-auth.bat` |
| Tắt tự chạy cùng Windows | `javis-autostart.bat uninstall` |
| Tắt tác vụ tự bật lại | `javis-watchdog.bat uninstall` |

Vài tệp vẫn mang tên `javis` vì ứng dụng tìm chúng theo tên này, đừng đổi tên.

**Cập nhật khi cài bằng zip:** tải zip mới, chép đè vào `C:\adt-os`, rồi bấm `CAP-NHAT-WINDOWS.bat`. Đừng xoá thư mục cũ, vì dữ liệu nằm trong đó.

**Sao lưu:** bấm `stop-javis.bat`, chép cả thư mục `C:\adt-os` sang nơi khác, rồi mở lại. Phiên đăng nhập Claude và ChatGPT nằm trong thư mục người dùng Windows, sang máy mới thì đăng nhập lại.

**Gỡ:** chạy hai lệnh `uninstall` ở bảng trên, bấm `stop-javis.bat`, rồi xoá `C:\adt-os`. Xoá thư mục này là xoá luôn dữ liệu.

## Cách 2. Docker Desktop

1. Cài [Docker Desktop](https://www.docker.com/products/docker-desktop/), mở lên và chờ báo **Engine running**.
2. Mở PowerShell và chạy:

   ```
   cd C:\adt-os
   docker compose up -d --build
   ```

   Lần đầu mất khoảng 5-15 phút.
3. Mở `http://localhost:7777` và tạo tài khoản chủ.

| Việc | Lệnh, chạy trong `C:\adt-os` |
|---|---|
| Xem trạng thái, log | `docker compose ps`, `docker logs --tail 100 adt-os` |
| Dừng, chạy lại | `docker compose stop`, `docker compose start` |
| Cập nhật | `git pull` (hoặc chép đè mã mới), rồi `docker compose up -d --build` |
| Đổi cổng | Tạo tệp `.env` có dòng `ADT_PORT=7778`, rồi `docker compose up -d` |

> **Đừng chạy `docker compose down -v`.** Tuỳ chọn `-v` xoá sạch dữ liệu.

## Khi gặp lỗi

| Hiện tượng | Cách xử lý |
|---|---|
| Trang không mở | Chờ một phút rồi tải lại. Vẫn lỗi thì xem `server\javis.log` (cách 1) hoặc `docker logs adt-os` (cách 2). |
| `pip install THAT BAI` | Kiểm tra Internet và phần mềm diệt virus, xoá thư mục `.venv`, chạy lại `CAI-DAT-WINDOWS.bat`. |
| Models báo "CLI chưa cài" | Bấm `stop-javis.bat` rồi `MO-ADT-OS.bat`. Vẫn thiếu thì chạy lại `CAI-DAT-WINDOWS.bat`. |
| Cổng 7777 đã có chương trình dùng | Cách 1: bộ cài **tự tắt** chương trình đang giữ cổng này, nên hãy lưu việc trước khi cài. Cách 2: đổi cổng như bảng trên. |
| `Filename too long` khi clone | Chạy `git config --global core.longpaths true` rồi clone lại. |
| `Repository not found` khi clone | Tài khoản GitHub đang đăng nhập chưa có quyền vào repo. |
