# Thêm ChatGPT và đổi giữa các AI trên thẻ

Thẻ 296×128 chỉ đủ chỗ cho **2 cột**. Dự án hỗ trợ 3 AI (Claude, Gemini, ChatGPT) và bạn **chọn 2 trong 3**
để hiển thị. Đổi bất cứ lúc nào chỉ bằng một lệnh.

## 1. Đổi giữa các AI (làm hằng ngày)

```bash
python manage.py use                       # xem đang hiển thị gì
python manage.py use claude chatgpt        # cột trái = Claude, cột phải = ChatGPT
python manage.py use gemini chatgpt
python manage.py use claude gemini         # về mặc định
python manage.py use chatgpt               # gõ 1 AI: thay vào cột phải, giữ AI còn lại ở cột trái
python manage.py use gemini claude         # đổi thứ tự trái/phải cũng được
```
(Windows: `manage.cmd use claude chatgpt`. Linux/macOS: `python3`.)

Sau khi đổi, thẻ tự vẽ lại ở lần cập nhật kế tiếp (tối đa 30 phút), hoặc cập nhật ngay:
```bash
python manage.py run-now        # đã cài chạy tự động
python main.py                  # chưa cài chạy tự động (Windows: .venv\Scripts\python main.py)
```
Lệnh `use` chỉ ghi mục `[display] show = [...]` trong `config.toml` (giữ nguyên khoá bí mật). Bạn cũng có thể
sửa tay mục đó; sai cú pháp thì chương trình tự dùng mặc định Claude + Gemini.

Chỉ **2 AI đang hiển thị** mới bị gọi dữ liệu. AI không hiển thị không tốn request, không cần đăng nhập.

## 2. Cài ChatGPT (một lần)

Dự án lấy hạn mức ChatGPT **Plus/Pro** (phiên 5 giờ + tuần, chính là hạn mức Codex) từ token của **Codex CLI**,
giống cách lấy dữ liệu Claude từ Claude Code.

1. Cài Codex CLI (cần Node.js): `npm install -g @openai/codex` (hoặc `brew install codex` trên macOS).
2. Đăng nhập: chạy `codex login` → chọn **Sign in with ChatGPT** → đăng nhập tài khoản ChatGPT của bạn.
3. Kiểm tra file đăng nhập có tồn tại: `~/.codex/auth.json` (Windows: `%USERPROFILE%\.codex\auth.json`).
   Không thấy file → thêm dòng `cli_auth_credentials_store = "file"` vào `~/.codex/config.toml`, rồi `codex login` lại.
4. Thử lấy dữ liệu: `python fetch_chatgpt.py` → phải in gói (PLUS/PRO) và % của 5H, 7D.
5. Chọn hiển thị: `python manage.py use claude chatgpt`, rồi `python manage.py status` (mục ChatGPT phải `[OK]`).

Chương trình **chỉ đọc** `auth.json`, không in token, không ghi lại, không đưa lên Git.

### Khi token hết hạn
Token ChatGPT khác Claude: chương trình **không tự làm mới** được (Codex không có lệnh làm mới riêng).
Nếu thẻ hiện dấu `!` đỏ ở cột ChatGPT hoặc `status` báo token hết hạn: mở Codex CLI một lần (gõ `codex`, thoát
bằng Ctrl+C) – Codex tự làm mới đăng nhập. Hết hạn kéo dài nhiều ngày nên hiếm gặp.

### Đổi tài khoản ChatGPT
```bash
python manage.py switch-account chatgpt     # codex logout + codex login + xoá cache
```

## 3. Hạn chế cần biết
- Endpoint hạn mức là **nội bộ, không công khai** của OpenAI, có thể đổi bất cứ lúc nào. Khi đó thẻ giữ số cũ kèm
  dấu `!`; chạy `python fetch_chatgpt.py --raw` để xem dữ liệu gốc và báo lại để cập nhật code.
- Số liệu là hạn mức **Codex** của gói ChatGPT, không phải số tin nhắn chat thường trên web (OpenAI không công bố).
- Gói Free thường chỉ có hạn mức tuần: cột 5H sẽ hiện `--`.
- Code ChatGPT đã được kiểm thử với dữ liệu giả có cấu trúc dự kiến; **chưa thử với tài khoản ChatGPT thật** –
  lần chạy đầu bạn hãy dùng `fetch_chatgpt.py --raw` để đối chiếu.
