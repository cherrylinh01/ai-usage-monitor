# Nhờ bạn test giúp: hiển thị hạn mức ChatGPT

Cảm ơn bạn đã test! Dự án đọc **% hạn mức ChatGPT (Plus/Pro)** và hiển thị trên thẻ E-ink. Phần ChatGPT
**chưa từng chạy với tài khoản thật**, nên mình cần bạn chạy thử và báo kết quả. **Không cần có thẻ E-ink**
– chỉ cần máy tính và tài khoản ChatGPT **Plus hoặc Pro** (gói Free chỉ có hạn mức tuần, vẫn test được).

⏱ Khoảng 10–15 phút · 🔒 Chương trình chỉ **đọc** file đăng nhập Codex trên máy bạn, không in token, không gửi
đi đâu ngoài chính ChatGPT.

## Bước 1 – Cài công cụ
Cần: **Python 3.11+**, **Git**, **Node.js** (để cài Codex CLI).

| | Cách cài |
|---|---|
| Windows | cài từ python.org (tích *Add python.exe to PATH*), git-scm.com, nodejs.org |
| macOS | `brew install python git node` |
| Ubuntu/Debian | `sudo apt install -y git python3 python3-venv nodejs npm` |

Kiểm tra: `python3 --version` (Windows: `py -3 --version`) phải từ 3.11 trở lên.

## Bước 2 – Tải code
```bash
git clone https://github.com/cherrylinh01/ai-usage-monitor.git
cd ai-usage-monitor
python3 manage.py setup          # Windows: py -3 manage.py setup
```
(Nếu repo hỏi đăng nhập GitHub: nhờ chủ dự án thêm bạn làm collaborator, hoặc dùng bản zip họ gửi.)

## Bước 3 – Cài Codex CLI và đăng nhập ChatGPT
```bash
npm install -g @openai/codex
codex login                       # chọn "Sign in with ChatGPT", đăng nhập tài khoản CỦA BẠN trên trình duyệt
```
Máy không mở được trình duyệt (server/SSH): dùng `codex login --device-auth` nếu có, hoặc đăng nhập trên máy khác.

**Kiểm tra:** file này phải tồn tại
- macOS/Linux: `ls ~/.codex/auth.json`
- Windows (PowerShell): `dir $env:USERPROFILE\.codex\auth.json`

Không thấy file? Thêm dòng `cli_auth_credentials_store = "file"` vào `~/.codex/config.toml`, rồi `codex login` lại.

## Bước 4 – Chạy thử (bước quan trọng nhất)
Dùng Python trong `.venv` (Windows: `.venv\Scripts\python`, macOS/Linux: `.venv/bin/python`):
```bash
.venv/bin/python fetch_chatgpt.py
```
**Kết quả đúng:** in ra gói (PLUS/PRO) và 2 dòng `Phiên 5 giờ : xx%`, `Tuần : xx%`.
So với số trong ChatGPT/Codex của bạn (trong Codex gõ `/status`) xem có **gần khớp** không.

## Bước 5 – Xem ảnh sẽ hiện trên thẻ
```bash
.venv/bin/python manage.py use claude chatgpt     # chọn 2 AI hiển thị (chưa có Claude cũng không sao)
.venv/bin/python main.py --no-ble                  # vẽ ảnh, KHÔNG gửi lên thẻ
```
Mở file **`preview.png`** trong thư mục dự án: cột ChatGPT phải có icon, nhãn gói, % và giờ reset.
(Chưa đăng nhập Claude thì cột Claude hiện `--%` và dấu `!` đỏ – bình thường.)

## Bước 6 – Gửi kết quả cho mình
Chạy lệnh dưới (đã **che mọi chuỗi** như email/mã tài khoản, chỉ giữ cấu trúc và số):
```bash
.venv/bin/python fetch_chatgpt.py --shape
```
Rồi gửi mình **4 thứ** (copy vào tin nhắn):
1. Hệ điều hành + `python3 --version`.
2. Kết quả Bước 4 (đúng/sai, có khớp số trong ChatGPT không).
3. Kết quả `--shape` ở trên.
4. Ảnh `preview.png` (hoặc mô tả cột ChatGPT hiện ra sao).

> ⚠️ **Đừng gửi** file `~/.codex/auth.json`, `config.toml`, hay kết quả `--raw` – chúng chứa token/thông tin cá nhân.

## Nếu gặp lỗi
| Thông báo | Cách xử lý |
|---|---|
| `Chưa có .../auth.json` | Làm lại Bước 3 (có thể cần dòng `cli_auth_credentials_store = "file"`) |
| `Token ChatGPT đã hết hạn` | Gõ `codex` một lần rồi thoát (Ctrl+C), chạy lại Bước 4 |
| `HTTP Error 401/403` | Đăng nhập lại: `codex logout` rồi `codex login` |
| `HTTP Error 404` / thấy `None%` | OpenAI có thể đã đổi endpoint → gửi mình kết quả `--shape` |
| `python` không tìm thấy | Windows dùng `py -3`; macOS/Linux dùng `python3` |

## Dọn dẹp sau khi test (tuỳ chọn)
Xoá thư mục `ai-usage-monitor`. Muốn đăng xuất Codex: `codex logout`.
