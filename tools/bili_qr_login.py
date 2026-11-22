"""One-shot Bilibili QR login: generate a QR PNG and poll until confirmed.

Writes cookies.json (0600) to BILI_OUT (default
%LOCALAPPDATA%\BiliUpload). Cookie values are never printed to stdout.
Exit codes: 0 success, 3 expired, 4 timeout, 5 confirmed but incomplete.
"""

import json
import os
import sys
import time
import urllib.parse
from datetime import datetime

import qrcode
import requests

OUT_DIR = os.environ.get(
    "BILI_OUT", os.path.join(os.path.expanduser("~"), "AppData", "Local", "BiliUpload")
)
QR_PNG = os.path.join(OUT_DIR, "login-qr.png")
COOKIE_JSON = os.path.join(OUT_DIR, "cookies.json")
PROXY = "http://127.0.0.1:7890"
UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36"
)
COOKIE_NAMES = ("SESSDATA", "bili_jct", "DedeUserID", "DedeUserID__ckMd5", "sid")


def make_session(use_proxy):
    session = requests.Session()
    if use_proxy:
        session.proxies = {"http": PROXY, "https": PROXY}
    session.headers.update({"User-Agent": UA, "Referer": "https://www.bilibili.com/"})
    return session


def generate(session):
    r = session.get(
        "https://passport.bilibili.com/x/passport-login/web/qrcode/generate",
        params={"source": "main-fe-header"},
        timeout=20,
    )
    data = r.json()
    if data.get("code") != 0:
        raise RuntimeError(f"generate failed: {data.get('code')} {data.get('message')}")
    return data["data"]["url"], data["data"]["qrcode_key"]


def collect_cookies(session, redirect_url):
    cookies = {c.name: c.value for c in session.cookies}
    if redirect_url:
        query = urllib.parse.urlparse(redirect_url).query
        for name, value in urllib.parse.parse_qsl(query):
            if name in COOKIE_NAMES and value:
                cookies[name] = value
    return {k: cookies[k] for k in COOKIE_NAMES if k in cookies}


def save_result(session, cookies):
    nav = {}
    try:
        r = session.get("https://api.bilibili.com/x/web-interface/nav", timeout=20)
        data = r.json().get("data", {})
        nav = {
            "isLogin": bool(data.get("isLogin")),
            "uname": data.get("uname", ""),
            "mid": data.get("mid", 0),
        }
    except Exception as exc:  # noqa: BLE001
        nav = {"error": str(exc)}

    payload = {
        "saved_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "source": "bilibili_qr_login",
        "cookies": cookies,
        "nav": nav,
    }
    os.makedirs(OUT_DIR, exist_ok=True)
    fd = os.open(COOKIE_JSON, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=2)
    return nav


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    session = make_session(False)
    mode = "direct"
    try:
        url, key = generate(session)
    except Exception:
        session = make_session(True)
        mode = "proxy"
        url, key = generate(session)
    print(f"CONN {mode}", flush=True)

    img = qrcode.QRCode(box_size=12, border=4)
    img.add_data(url)
    img.make(fit=True)
    img.make_image(fill_color="black", back_color="white").save(QR_PNG)
    print(f"QR {QR_PNG}", flush=True)
    print("WAITING scan with Bilibili mobile app (180s window)", flush=True)

    deadline = time.time() + 180
    last_state = None
    while time.time() < deadline:
        try:
            r = session.get(
                "https://passport.bilibili.com/x/passport-login/web/qrcode/poll",
                params={"qrcode_key": key, "source": "main-fe-header"},
                timeout=20,
            )
            data = r.json().get("data", {})
            code = data.get("code")
        except Exception as exc:  # noqa: BLE001
            print(f"POLL_ERR {exc}", flush=True)
            time.sleep(2)
            continue

        if code == 0:
            cookies = collect_cookies(session, data.get("url", ""))
            if "SESSDATA" not in cookies:
                print("ERROR confirmed but SESSDATA missing", flush=True)
                return 5
            nav = save_result(session, cookies)
            print(
                "SUCCESS names="
                + ",".join(cookies)
                + f" uname={nav.get('uname', '?')} mid={nav.get('mid', '?')}",
                flush=True,
            )
            print(f"SAVED {COOKIE_JSON}", flush=True)
            return 0
        if code == 86090 and last_state != code:
            print("SCANNED waiting for confirm on phone", flush=True)
        elif code == 86038:
            print("EXPIRED", flush=True)
            return 3
        last_state = code
        time.sleep(1.5)

    print("TIMEOUT", flush=True)
    return 4


if __name__ == "__main__":
    sys.exit(main())
