"""Lấy % hạn mức ChatGPT (Plus/Pro) – phiên 5 giờ + tuần – từ thông tin đăng nhập của Codex CLI.

Cách hoạt động giống fetch_claude.py: đọc token mà Codex CLI đã lưu (~/.codex/auth.json), gọi endpoint
usage mà chính Codex dùng cho lệnh /status. Đây là endpoint NỘI BỘ, không công khai -> có thể đổi bất cứ lúc nào;
khi đó thẻ hiện số cũ kèm dấu "!" thay vì bị lỗi.

  python fetch_chatgpt.py          lấy + in kết quả đã rút gọn
  python fetch_chatgpt.py --raw    in JSON gốc (để gỡ lỗi khi OpenAI đổi định dạng; CÓ THỂ chứa email/mã tài khoản)
  python fetch_chatgpt.py --shape  in JSON gốc đã che chuỗi (chỉ giữ cấu trúc + số) -> an toàn để gửi cho người khác

Token không bao giờ được in ra hay ghi lại; file auth.json chỉ được ĐỌC, không bao giờ ghi.
"""
import base64
import json
import os
import sys
import time
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

USAGE_URL = "https://chatgpt.com/backend-api/wham/usage"
CACHE_FILE = Path(__file__).resolve().parent / "cache" / "chatgpt.json"


def auth_file() -> Path:
    """Codex lưu ở $CODEX_HOME/auth.json, mặc định ~/.codex/auth.json (giống nhau trên macOS/Windows/Linux)."""
    return Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex") / "auth.json"


def read_auth() -> dict:
    path = auth_file()
    if not path.exists():
        raise FileNotFoundError(
            f"Chưa có {path}. Cài Codex CLI và chạy 'codex login' (chọn Sign in with ChatGPT). "
            "Nếu đã đăng nhập mà vẫn không có file: đặt cli_auth_credentials_store = \"file\" trong ~/.codex/config.toml "
            "rồi đăng nhập lại.")
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    tokens = data.get("tokens") or {}
    if not tokens.get("access_token"):
        raise ValueError("auth.json không có access_token (đăng nhập bằng API key thì không có hạn mức ChatGPT)")
    return tokens


def jwt_claims(token: str) -> dict:
    """Đọc phần nội dung của JWT (không kiểm chữ ký – chỉ để biết hạn dùng và gói)."""
    try:
        part = token.split(".")[1]
        return json.loads(base64.urlsafe_b64decode(part + "=" * (-len(part) % 4)))
    except (IndexError, ValueError):
        return {}


def check_not_expired(tokens: dict) -> None:
    exp = jwt_claims(tokens["access_token"]).get("exp")
    if exp and exp < time.time() + 60:
        raise PermissionError("Token ChatGPT đã hết hạn -> mở Codex CLI một lần (gõ 'codex') để nó tự làm mới đăng nhập")


def fetch_raw_usage(tokens: dict) -> dict:
    headers = {"Authorization": f"Bearer {tokens['access_token']}", "User-Agent": "ai-usage-monitor",
               "Accept": "application/json"}
    account = tokens.get("account_id") or \
        (jwt_claims(tokens["access_token"]).get("https://api.openai.com/auth") or {}).get("chatgpt_account_id")
    if account:
        headers["ChatGPT-Account-Id"] = account
    with urllib.request.urlopen(urllib.request.Request(USAGE_URL, headers=headers), timeout=15) as resp:
        return json.load(resp)


def _window(block: dict | None) -> dict:
    """1 cửa sổ hạn mức -> {percent, resets_at (ISO UTC)}."""
    block = block or {}
    pct = block.get("used_percent")
    reset = None
    if block.get("reset_at"):
        reset = datetime.fromtimestamp(float(block["reset_at"]), timezone.utc).isoformat()
    elif block.get("reset_after_seconds") is not None:
        reset = (datetime.now(timezone.utc) + timedelta(seconds=float(block["reset_after_seconds"]))).isoformat()
    return {"percent": round(pct) if pct is not None else None, "resets_at": reset}


def plan_label(raw: dict, tokens: dict) -> str:
    plan = raw.get("plan_type") or \
        (jwt_claims(tokens["access_token"]).get("https://api.openai.com/auth") or {}).get("chatgpt_plan_type") or ""
    return plan.upper()[:4] or "?"      # PLUS / PRO / FREE – tối đa 4 ký tự cho vừa nhãn trên thẻ


def parse_usage(raw: dict, tokens: dict) -> dict:
    """Ghép 2 cửa sổ theo độ dài (≤ 6 giờ = phiên, dài hơn = tuần); thiếu thông tin thì theo thứ tự primary/secondary."""
    limit = raw.get("rate_limit") or {}
    primary, secondary = limit.get("primary_window"), limit.get("secondary_window")
    session, weekly = primary, secondary
    for blk in (primary, secondary):
        secs = (blk or {}).get("limit_window_seconds")
        if secs:
            if secs <= 6 * 3600:
                session = blk
            else:
                weekly = blk
    if session is weekly:                   # chỉ có 1 cửa sổ dài (vd. gói Free): coi là tuần
        session = None
    return {"plan": plan_label(raw, tokens), "session": _window(session), "weekly": _window(weekly),
            "fetched_at": datetime.now(timezone.utc).isoformat(), "stale": False}


def get_chatgpt_usage() -> dict:
    """Hàm chính cho các module khác gọi. Không bao giờ crash: lỗi thì trả cache."""
    try:
        tokens = read_auth()
        check_not_expired(tokens)
        result = parse_usage(fetch_raw_usage(tokens), tokens)
        CACHE_FILE.parent.mkdir(exist_ok=True)
        CACHE_FILE.write_text(json.dumps(result, indent=2), encoding="utf-8")
        return result
    except Exception as e:  # noqa: BLE001 – lỗi mạng/định dạng/đăng nhập: ghi log rồi dùng cache
        print(f"[chatgpt] lỗi: {e!r} -> dùng dữ liệu cache", file=sys.stderr)
        if CACHE_FILE.exists():
            cached = json.loads(CACHE_FILE.read_text(encoding="utf-8"))
            cached["stale"] = True
            return cached
        empty = {"percent": None, "resets_at": None}
        return {"plan": None, "session": empty, "weekly": dict(empty), "fetched_at": None, "stale": True}


def mask(value):
    """Che mọi chuỗi (email, id, tên...) nhưng giữ khoá, số, true/false -> đủ để gỡ lỗi định dạng."""
    if isinstance(value, dict):
        return {k: mask(v) for k, v in value.items()}
    if isinstance(value, list):
        return [mask(v) for v in value]
    return "<chuỗi>" if isinstance(value, str) else value


if __name__ == "__main__":
    if "--shape" in sys.argv:
        print(json.dumps(mask(fetch_raw_usage(read_auth())), indent=2, ensure_ascii=False))
        sys.exit()
    if "--raw" in sys.argv:
        print(json.dumps(fetch_raw_usage(read_auth()), indent=2, ensure_ascii=False))
        sys.exit()
    u = get_chatgpt_usage()
    print(json.dumps(u, indent=2))
    print(f"\nGói        : {u.get('plan')}  {'(DỮ LIỆU CŨ – xem dòng lỗi phía trên)' if u['stale'] else ''}")
    print(f"Phiên 5 giờ : {u['session']['percent']}%")
    print(f"Tuần        : {u['weekly']['percent']}%")
