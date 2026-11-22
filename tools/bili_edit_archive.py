"""Edit an existing Bilibili archive's title/desc/tags via the web edit API.

Keeps cover, tid, copyright, privacy (is_only_self) and scheduled time intact.
Reads cookies from tools/bili_qr_login.py output; never prints secrets.
"""

import json
import os
import sys
import time

import requests

HOME = os.path.expanduser("~")
SRC = os.environ.get(
    "BILI_COOKIES", os.path.join(HOME, "AppData", "Local", "BiliUpload", "cookies.json")
)
AID = int(os.environ.get("BILI_AID", "117648482437461"))
CID = int(os.environ.get("BILI_CID", "43767760402"))

TITLE = "AMD轻薄本功耗自己定：10W静音 / 25W均衡 / 45W性能，一键切换"
DESC = (
    "风扇吵、续航短？给 AMD 轻薄本的 CPU 功耗上限自己定。\n"
    "\n"
    "· 10W 静音长续航 · 25W 日常均衡 · 45W 插电性能\n"
    "· 三个预设随便改，也能直接输入任意瓦数\n"
    "· 电池 / 外接分别设自动策略，或完全手动\n"
    "· 实时显示 STAPM / Fast / Slow、温度、供电状态\n"
    "· 开源免费，便携 ZIP 解压即用\n"
    "\n"
    "下载与文档：https://github.com/syttys123/amd-mobile-power\n"
    "\n"
    "视频为隔离模拟数据演示，未改动录制机器硬件。实机验证机型 Ryzen 7 8845HS；"
    "其他 AMD 型号请先导出只读诊断确认能力，再从小数值试用。充电宝通常被识别为外接电源。"
)
TAGS = "AMD,Ryzen,轻薄本,功耗,续航,Windows,开源,RyzenAdj,笔记本"


def main():
    with open(SRC, "r", encoding="utf-8") as fh:
        cookies = json.load(fh)["cookies"]
    csrf = cookies["bili_jct"]

    session = requests.Session()
    session.cookies.update(cookies)
    session.headers.update(
        {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                "(KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36"
            ),
            "Referer": "https://member.bilibili.com/platform/upload-manager/article",
            "Origin": "https://member.bilibili.com",
        }
    )

    # Fetch current archive so we preserve cover/tid/privacy/schedule.
    r = session.get(
        "https://member.bilibili.com/x/web/archives",
        params={"pn": 1, "ps": 5},
        timeout=20,
    )
    data = json.loads(r.content.decode("gbk", "replace"))
    target = None
    for item in data.get("data", {}).get("arc_audits", []):
        if item.get("Archive", {}).get("aid") == AID:
            target = item["Archive"]
            break
    if target is None:
        print("ARCHIVE_NOT_FOUND", flush=True)
        return 2

    payload = {
        "aid": AID,
        "copyright": target.get("copyright", 1),
        "source": target.get("source", ""),
        "tid": target.get("tid", 230),
        "cover": target.get("cover", ""),
        "title": TITLE,
        "desc_format_id": target.get("desc_format_id", 9999),
        "desc": DESC,
        "dynamic": "",
        "tag": TAGS,
        "videos": [
            {"filename": f"ugcupos/bup/{AID}.mp4", "title": TITLE, "desc": ""}
        ],
        "no_reprint": target.get("no_reprint", 0),
        "open_elec": 0,
        "interactive": 0,
        "mission_id": 0,
        "dolby": 0,
        "lossless_music": 0,
        "is_only_self": target.get("is_only_self", 1),
        "dtime": target.get("dtime"),
    }

    ts = int(time.time() * 1000)
    r = session.post(
        f"https://member.bilibili.com/x/vu/web/edit?t={ts}&csrf={csrf}",
        json=payload,
        timeout=30,
    )
    body = r.json()
    print(f"EDIT code={body.get('code')} message={body.get('message')}", flush=True)
    if body.get("code") != 0:
        print(json.dumps(body, ensure_ascii=False)[:400], flush=True)
        return 3
    print("EDIT_OK", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
