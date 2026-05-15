import requests, json, os, time

COOKIES = {
    "GETAFREE_USER_ID": os.environ["FL_USER_ID"],
    "session2": os.environ["FL_SESSION2"],
    "GETAFREE_AUTH_HASH_V2": os.environ["FL_AUTH_HASH"],
    "GETAFREE_NOTNEW": "true",
}
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
    "Accept": "*/*",
    "Referer": "https://www.freelancer.co.id/",
}
BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT_ID   = os.environ["TELEGRAM_CHAT_ID"]
STATE_FILE = "fl_monitor_state.json"

def send_telegram(msg):
    try:
        r = requests.post(
            f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
            json={"chat_id": CHAT_ID, "text": msg, "parse_mode": "HTML"}, timeout=10)
        print(f"[TG] {r.status_code} - {msg[:60]}")
    except Exception as e:
        print(f"[TG ERROR] {e}")

def load_state():
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE) as f:
                return json.load(f)
        except:
            pass
    return {"last_msg_count": 0, "awarded_count": 0, "last_check": 0}

def save_state(s):
    with open(STATE_FILE, "w") as f:
        json.dump(s, f)

def main():
    state = load_state()
    alerts = []

    # Check session & user info
    r = requests.get("https://www.freelancer.co.id/api/users/0.1/self/",
        cookies=COOKIES, headers=HEADERS, timeout=10)
    if r.status_code != 200 or r.json().get("status") != "success":
        print("[WARN] Session expired or API unreachable.")
        return

    user = r.json()["result"]
    print(f"[OK] @{user.get('username')} | unread: {user.get('unread_messages', 0)}")

    # Check unread messages
    unread = user.get("unread_messages") or 0
    prev_unread = state.get("last_msg_count", 0)
    if unread > prev_unread:
        diff = unread - prev_unread
        alerts.append(
            f"<b>Pesan baru di Freelancer ({diff} pesan)</b>\n"
            f"Total unread: {unread}\n"
            f"Buka: https://www.freelancer.co.id/messages"
        )
    state["last_msg_count"] = unread

    # Check manage/proposals for Awarded status
    try:
        r2 = requests.get("https://www.freelancer.co.id/manage/proposals",
            cookies=COOKIES, headers=HEADERS, timeout=15)
        awarded_count = r2.text.lower().count("awarded")
        prev_awarded = state.get("awarded_count", 0)
        if awarded_count > prev_awarded:
            alerts.append(
                "<b>BID DITERIMA di Freelancer!</b>\n"
                "Ada project berstatus Awarded di akun @YanRane\n"
                "Cek: https://www.freelancer.co.id/manage/proposals"
            )
        state["awarded_count"] = awarded_count
    except Exception as e:
        print(f"[PROPOSALS ERR] {e}")

    for alert in alerts:
        send_telegram(alert)

    if not alerts:
        print("[OK] Tidak ada event baru.")

    state["last_check"] = int(time.time())
    save_state(state)

if __name__ == "__main__":
    main()
