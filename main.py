import os, time, hmac, hashlib, requests

KEY = os.environ["BINANCE_KEY"]
SECRET = os.environ["BINANCE_SECRET"]
TOPIC = "bal-x7k29qpz83"
END = time.time() + 350 * 60


def get_balance():
    q = f"timestamp={int(time.time()*1000)}&recvWindow=10000"
    sig = hmac.new(SECRET.encode(), q.encode(), hashlib.sha256).hexdigest()
    r = requests.get(
        f"https://fapi.binance.com/fapi/v2/account?{q}&signature={sig}",
        headers={"X-MBX-APIKEY": KEY},
        timeout=15,
    )
    j = r.json()
    if "code" in j:
        raise Exception(j.get("msg", str(j["code"])))
    return float(j["totalMarginBalance"])


def notify(text):
    try:
        requests.post(f"https://ntfy.sh/{TOPIC}", data=text.encode("utf-8"), timeout=10)
    except Exception:
        pass


prev = None
while time.time() < END:
    start = time.time()
    try:
        bal = get_balance()
        if prev is None or bal == prev:
            emoji = "⚪️"
        elif bal > prev:
            emoji = "🟢"
        else:
            emoji = "🔴"
        notify(f"{emoji} {bal:.4f}")
        prev = bal
    except Exception as e:
        notify(f"⚠️ {e}")
    time.sleep(max(1, 60 - (time.time() - start)))
