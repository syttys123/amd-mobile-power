"""Exchange web QR-login cookies for a BiliTV credential (biliup-rs format).

Mirrors biliup-rs `login_by_web_cookies`: request a TV auth_code, confirm it
with the web session (SESSDATA + bili_jct), then poll for the token pair.
Reads cookies.json written by tools/bili_qr_login.py and writes the
biliup-rs LoginInfo JSON. Secrets are never printed.
"""

import hashlib
import json
import os
import sys
import time
import urllib.parse

import requests

APPKEY = "4409e2ce8ffd12b8"
APPSEC = "59b43e04ad6965f34319062b478f83dd"
UA = (
    "Mozilla/5.0 (X11; Linux x86_64; rv:38.0) Gecko/20100101 "
    "Firefox/38.0 Iceweasel/38.2.1 BiliApp"
)

HOME = os.path.expanduser("~")
SRC = os.environ.get(
    "BILI_COOKIES", os.path.join(HOME, "AppData", "Local", "BiliUpload", "cookies.json")
)
DST = os.environ.get(
    "BILI_TV_COOKIES",
    os.path.join(HOME, "AppData", "Local", "BiliUpload", "biliup-rs", "cookies.json"),
)


def sign(params):
    query = urllib.parse.urlencode(sorted(params.items()))
    return hashlib.md5((query + APPSEC).encode()).hexdigest()


def signed(params):
    payload = dict(params)
    payload["sign"] = sign(payload)
    return payload


def main():
    with open(SRC, "r", encoding="utf-8") as fh:
        cookies = json.load(fh)["cookies"]
    sessdata = cookies["SESSDATA"]
    bili_jct = cookies["bili_jct"]

    session = requests.Session()
    session.headers.update({"User-Agent": UA, "Referer": "https://www.bilibili.com/"})

    ts = int(time.time())
    r = session.post(
        "https://passport.bilibili.com/x/passport-tv-login/qrcode/auth_code",
        data=signed({"appkey": APPKEY, "local_id": "0", "ts": str(ts)}),
        timeout=20,
    )
    body = r.json()
    if body.get("code") != 0:
        print(f"AUTH_CODE_FAIL {body.get('code')} {body.get('message')}", flush=True)
        return 2
    auth_code = body["data"]["auth_code"]
    print("AUTH_CODE ok", flush=True)

    r = session.post(
        "https://passport.bilibili.com/x/passport-tv-login/h5/qrcode/confirm",
        data={"auth_code": auth_code, "csrf": bili_jct, "scanning_type": "3"},
        headers={
            "Cookie": f"SESSDATA={sessdata}; bili_jct={bili_jct}",
            "Origin": "https://passport.bilibili.com",
            "Referer": "https://passport.bilibili.com/mobile/h5-confirm.html",
        },
        timeout=20,
    )
    confirm = r.json()
    if confirm.get("code") != 0:
        print(f"CONFIRM_FAIL {confirm.get('code')} {confirm.get('message')}", flush=True)
        return 3
    print("CONFIRM ok", flush=True)

    deadline = time.time() + 60
    info = None
    while time.time() < deadline:
        r = session.post(
            "https://passport.bilibili.com/x/passport-tv-login/qrcode/poll",
            data=signed(
                {"appkey": APPKEY, "auth_code": auth_code, "local_id": "0", "ts": str(ts)}
            ),
            timeout=20,
        )
        body = r.json()
        code = body.get("code")
        if code == 0:
            info = body["data"]
            break
        if code != 86039:
            print(f"POLL_FAIL {code} {body.get('message')}", flush=True)
            return 4
        time.sleep(1.5)
    if info is None:
        print("POLL_TIMEOUT", flush=True)
        return 5

    token = info.get("token_info", {})
    if not token.get("access_token"):
        print("NO_ACCESS_TOKEN", flush=True)
        return 6

    payload = {
        "cookie_info": info.get("cookie_info", {"cookies": []}),
        "sso": info.get("sso", []),
        "token_info": token,
        "platform": "BiliTV",
    }
    os.makedirs(os.path.dirname(DST), exist_ok=True)
    fd = os.open(DST, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=2)

    print(
        "SUCCESS platform=BiliTV mid={} expires_in={} cookies={}".format(
            token.get("mid"),
            token.get("expires_in"),
            len(payload["cookie_info"].get("cookies", [])),
        ),
        flush=True,
    )
    print(f"SAVED {DST}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
