# ADT-OS

Trợ lý AI tự cài trên máy của bạn: trò chuyện, giọng nói, bộ não ghi nhớ, cộng sự AI, quy trình và việc định kỳ. ADT-OS chạy bằng tài khoản Claude, ChatGPT hoặc khoá API của chính bạn.

| Cài ở đâu | Cách cài | Hướng dẫn |
|---|---|---|
| Máy tính Windows | Bấm đúp `CAI-DAT-WINDOWS.bat`, hoặc dùng Docker Desktop | [install-win.md](install-win.md) |
| VPS Linux | `sudo bash install-vps.sh` (Docker) | [install-vps.md](install-vps.md) |

Cài xong, mở menu **System** để xem **Intro** (giới thiệu) và **Help** (hướng dẫn sử dụng, tiếng Việt).

## Dữ liệu và mã nguồn

- Tệp `.env`, dữ liệu người dùng và bản sao lưu đã nằm trong `.gitignore`. Đừng đưa chúng lên GitHub.
- ADT-OS cập nhật từ chính repo này (`git pull`), không tải gì từ nguồn phát hành của Javis OS.
- Kho tiện ích và kết nối Zalo cá nhân vẫn tải từ máy chủ của tác giả Javis OS.

## Lên phiên bản Javis OS mới

ADT-OS 0.800.0 dựng từ Javis OS 0.800.0, commit `47942bfc36d863c26fcc671a887ed1d6f0d0039f`. Chép mã Javis OS mới vào một nhánh riêng, giữ lại các tệp của ADT-OS (`tools/adt_os/`, `server/claude_app_name.py`, `server/adt_defaults.py`, `dashboard/adt-mascot.webp`, `system/plugins/help`, `system/plugins/gioi-thieu`, các tệp cài đặt và hướng dẫn ở thư mục gốc), rồi chạy:

```
git add -A
python tools/adt_os/rebrand.py --write
python tools/adt_os/brand_assets.py      # cần: pip install pillow
python tools/adt_os/package.py
```

`package.py` dừng lại và chỉ ra chỗ cần xem nếu mã gốc đã đổi. Cài thử trước khi đưa lên máy thật.

Thư mục `tests/` là bộ test của Javis OS. Các test đọc bộ cài, workflow và tệp compose gốc sẽ báo lỗi, vì ADT-OS đã bỏ những tệp đó.

## Giấy phép

ADT-OS dựa trên [Javis OS](https://github.com/blogminhquy/javis-os), bản quyền © 2026 Nguyễn Minh Quý (blogminhquy), giấy phép MIT. Tệp [LICENSE](LICENSE) phải đi kèm mọi bản sao.
