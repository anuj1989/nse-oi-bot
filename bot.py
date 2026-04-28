import requests
import time

SYMBOL = "NIFTY"

BOT_TOKEN = "YOUR_BOT_TOKEN"
CHAT_ID = "YOUR_CHAT_ID"

headers = {"User-Agent": "Mozilla/5.0"}

def send(msg):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    requests.post(url, data={"chat_id": CHAT_ID, "text": msg})

def fetch():
    session = requests.Session()

    session.get("https://www.nseindia.com/option-chain", headers=headers)
    time.sleep(1)

    url = f"https://www.nseindia.com/api/option-chain-indices?symbol={SYMBOL}"
    data = session.get(url, headers=headers).json()

    spot = data["records"]["underlyingValue"]
    records = data["records"]["data"]

    total_ce = 0
    total_pe = 0

    strikes = []

    for r in records:
        if "CE" in r and "PE" in r:
            ce = r["CE"]
            pe = r["PE"]

            total_ce += ce["openInterest"]
            total_pe += pe["openInterest"]

            strikes.append(r)

    atm = min(strikes, key=lambda x: abs(x["strikePrice"] - spot))["strikePrice"]

    support = max(strikes, key=lambda x: x["PE"]["openInterest"])["strikePrice"]
    resistance = max(strikes, key=lambda x: x["CE"]["openInterest"])["strikePrice"]

    pcr = total_pe / total_ce if total_ce else 0

    if spot > resistance:
        signal = "🚀 BREAKOUT UP"
    elif spot < support:
        signal = "⚠️ BREAKDOWN"
    else:
        signal = "📊 RANGE BOUND"

    msg = f"""NIFTY OI UPDATE

Spot: {spot}
ATM: {atm}

Support: {support}
Resistance: {resistance}

PCR: {round(pcr, 2)}

Signal: {signal}
"""

    return msg

if __name__ == "__main__":
    msg = fetch()
    print(msg)
    send(msg)
