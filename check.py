#!/usr/bin/env python3
"""External uptime check for solocodelab.com (runs on GitHub Actions, outside the server).

Checks a few public URLs, keeps the last status in state.json (restored from the Actions cache),
and sends an ntfy message only when something changes:
  - up -> down: urgent alert (after a retry, so one slow request does not page you)
  - still down: a reminder at most once an hour
  - down -> up: "recovered" with the outage length
Only standard library. Env: NTFY_TOPIC (required to send), NTFY_SERVER (default https://ntfy.sh).
"""
import json, os, sys, time, urllib.error, urllib.request

CHECKS = [
    ("سایت", "https://solocodelab.com/"),
    ("Solo (چت)", "https://solocodelab.com/api/chat/health"),
    ("آزمون‌یار (api)", "https://api.solocodelab.com/get/"),
]
STATE = "state.json"
TOPIC = os.environ.get("NTFY_TOPIC", "")
SERVER = os.environ.get("NTFY_SERVER", "https://ntfy.sh")
REMIND_SECONDS = 3600


def probe(url, attempts=2):
    last = "?"
    for i in range(attempts):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "solocodelab-uptime/1.0 (+github actions)"})
            with urllib.request.urlopen(req, timeout=15) as r:
                if 200 <= r.status < 400:
                    return True, r.status
                last = r.status
        except urllib.error.HTTPError as e:
            last = e.code
        except Exception as e:  # noqa: BLE001
            last = type(e).__name__
        if i < attempts - 1:
            time.sleep(10)
    return False, last


def send(title, body, prio, tags):
    if not TOPIC:
        print("[no NTFY_TOPIC]", title, body)
        return
    req = urllib.request.Request(f"{SERVER}/{TOPIC}", data=body.encode("utf-8"), method="POST", headers={
        "Title": title.encode("utf-8").decode("latin-1"), "Priority": prio, "Tags": tags, "Click": "https://solocodelab.com/"})
    urllib.request.urlopen(req, timeout=30)


def fmt(sec):
    m = int(sec // 60)
    return f"{m // 60} ساعت و {m % 60} دقیقه" if m >= 60 else f"{m} دقیقه"


def main():
    now = time.time()
    try:
        st = json.load(open(STATE))
    except Exception:  # noqa: BLE001
        st = {"down": [], "since": None, "last_alert": 0}
    results = [(name, *probe(url)) for name, url in CHECKS]
    down = [f"{n} ({code})" for n, ok, code in results if not ok]
    print({n: (ok, code) for n, ok, code in results})
    if os.environ.get("TEST_ALERT"):
        send("✅ آزمایش نگهبان سایت", "این پیام آزمایشی است؛ نگهبان بیرونی solocodelab.com روشن است.\n" +
             ("الان همه‌چیز سالم است." if not down else "الان قطع: " + "، ".join(down)), "default", "test_tube")
        print("test alert sent")
    was_down = bool(st.get("down"))
    if down and not was_down:
        send("🔴 solocodelab.com قطع است", "از بیرون سرور (GitHub) جواب نمی‌دهد:\n" + "\n".join("• " + d for d in down) +
             "\n\nاقدام: پنل Parspack را ببینید (روشن بودن VPS، Reboot، کنسول).", "urgent", "rotating_light")
        st.update(down=down, since=now, last_alert=now)
    elif down and was_down:
        if now - st.get("last_alert", 0) >= REMIND_SECONDS:
            send("🔴 هنوز قطع است", f"مدت قطعی: {fmt(now - (st.get('since') or now))}\n" + "\n".join("• " + d for d in down), "high", "warning")
            st["last_alert"] = now
        st["down"] = down
    elif not down and was_down:
        send("🟢 solocodelab.com برگشت", f"همه‌ی بررسی‌ها دوباره سالم است. مدت قطعی: حدود {fmt(now - (st.get('since') or now))}.", "default", "white_check_mark")
        st = {"down": [], "since": None, "last_alert": 0}
    st["checked"] = int(now)
    json.dump(st, open(STATE, "w"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
