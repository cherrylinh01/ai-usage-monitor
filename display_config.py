"""Chọn 2 trong 3 AI hiển thị trên thẻ: [display] show = ["claude", "chatgpt"] trong config.toml.

Chỉ dùng thư viện chuẩn -> manage.py (chạy bằng Python hệ thống) cũng import được.
"""
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONFIG = ROOT / "config.toml"
ALL_AIS = ("claude", "gemini", "chatgpt")
DEFAULT_SHOW = ["claude", "gemini"]


def shown_ais() -> list[str]:
    """Đọc cặp AI đang hiển thị. Thiếu/sai -> mặc định Claude + Gemini (không bao giờ ném lỗi)."""
    try:
        cfg = tomllib.loads(CONFIG.read_text(encoding="utf-8-sig"))
        show = [str(n).lower() for n in cfg.get("display", {}).get("show", [])]
    except (OSError, ValueError, AttributeError):
        return list(DEFAULT_SHOW)
    if len(show) == 2 and show[0] != show[1] and all(n in ALL_AIS for n in show):
        return show
    return list(DEFAULT_SHOW)


def set_shown_ais(show: list[str]) -> None:
    """Ghi [display] show = [...] vào config.toml, giữ nguyên mọi phần khác (kể cả khoá bí mật)."""
    import re
    text = CONFIG.read_text(encoding="utf-8-sig")
    block = '[display]\nshow = [' + ", ".join(f'"{n}"' for n in show) + ']\n'
    if re.search(r"^\[display\]", text, re.M):
        # thay từ dòng [display] đến trước tiêu đề bảng kế tiếp (dòng bắt đầu bằng [chữ) hoặc hết file
        text = re.sub(r"^\[display\]\n(?:(?!\[[A-Za-z]).*\n?)*", block + "\n", text, count=1, flags=re.M)
    else:
        text = text.rstrip("\n") + "\n\n" + block
    CONFIG.write_text(text, encoding="utf-8")
