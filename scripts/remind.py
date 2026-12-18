#!/usr/bin/env python3
"""Send today's class reminder via Telegram and email."""

import json
import os
import smtplib
import ssl
import sys
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta
from email.message import EmailMessage
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
WEEKDAYS = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]


def load_schedule():
    with open(ROOT / "schedule.json", encoding="utf-8") as fh:
        return json.load(fh)


def today_in(tz_name):
    override = os.environ.get("FORCE_DATE", "").strip()
    if override:
        return date.fromisoformat(override)
    return datetime.now(ZoneInfo(tz_name)).date()


def find_day(schedule, today):
    monday = today - timedelta(days=today.weekday())
    week = schedule.get("weeks", {}).get(monday.isoformat())
    if not week:
        return None
    return week.get("days", {}).get(today.isoformat(), [])


def build_message(today, classes):
    wd = WEEKDAYS[today.weekday()]
    head = f"📚 今日上课提醒 · {today.month}月{today.day}日（{wd}）"
    if classes is None:
        lines = [head, "", "本周课表还没更新，记得把课表发给我哦～"]
    elif not classes:
        lines = [head, "", "今天没有课，好好休息 / 自由安排～"]
    else:
        lines = [head, ""]
        for item in classes:
            room = item.get("room") or "地点待定"
            lines.append(f"• {item['periods']}  {item['course']}  @ {room}")
    if today.weekday() == 4:
        lines += ["", "今天是周五～记得把下周课表发我（截图就行），我更新好后下周继续提醒你。"]
    return "\n".join(lines)


def send_telegram(text):
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not token or not chat_id:
        print("Telegram secrets missing, skipping")
        return False
    data = urllib.parse.urlencode(
        {"chat_id": chat_id, "text": text, "disable_web_page_preview": "true"}
    ).encode()
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    try:
        with urllib.request.urlopen(url, data=data, timeout=30) as resp:
            body = resp.read().decode("utf-8", "replace")
        print("Telegram:", body[:200])
        return '"ok":true' in body
    except Exception as exc:  # noqa: BLE001
        print("Telegram failed:", exc)
        return False


def send_email(subject, text):
    host = os.environ.get("SMTP_HOST", "").strip()
    port = int(os.environ.get("SMTP_PORT", "465") or 465)
    user = os.environ.get("SMTP_USER", "").strip()
    password = os.environ.get("SMTP_PASS", "").strip()
    mail_from = os.environ.get("MAIL_FROM", "").strip() or user
    mail_to = [x.strip() for x in os.environ.get("MAIL_TO", "").split(",") if x.strip()]
    if not (host and user and password and mail_to):
        print("Email secrets missing, skipping")
        return False
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = mail_from
    msg["To"] = ", ".join(mail_to)
    msg.set_content(text)
    try:
        if port == 465:
            with smtplib.SMTP_SSL(host, port, timeout=30, context=ssl.create_default_context()) as smtp:
                smtp.login(user, password)
                smtp.send_message(msg)
        else:
            with smtplib.SMTP(host, port, timeout=30) as smtp:
                smtp.starttls(context=ssl.create_default_context())
                smtp.login(user, password)
                smtp.send_message(msg)
        print("Email sent to", mail_to)
        return True
    except Exception as exc:  # noqa: BLE001
        print("Email failed:", exc)
        return False


def main():
    schedule = load_schedule()
    today = today_in(schedule.get("timezone", "Asia/Shanghai"))
    message = build_message(today, find_day(schedule, today))
    print(message)
    wd = WEEKDAYS[today.weekday()]
    subject = f"📚 今日上课提醒 · {today.month}月{today.day}日（{wd}）"
    results = [send_telegram(message), send_email(subject, message)]
    # At least one channel succeeding counts as success; fail only if all attempted channels failed.
    if any(results):
        return 0
    print("All channels failed or unconfigured", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
