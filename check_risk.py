import os
import requests

DISCORD_WEBHOOK_URL = os.environ["DISCORD_WEBHOOK_URL"]
ALPHASQUARED_API_URL = os.environ["ALPHASQUARED_API_URL"]  # From your dashboard
ALPHASQUARED_API_KEY = os.environ["ALPHASQUARED_API_KEY"]

def get_btc_risk():
    headers = {"Authorization": f"Bearer {ALPHASQUARED_API_KEY}"}
    resp = requests.get(ALPHASQUARED_API_URL, headers=headers, timeout=15)
    resp.raise_for_status()
    data = resp.json()
    # Adjust the JSON key below to match AlphaSquared's exact response field
    return float(data["risk"])

def get_action(risk):
    if risk < 20:
        return "🟢 **BUY ₱1,000** (Deep Accumulation: 0–19)"
    elif risk <= 40:
        return "🟢 **BUY ₱700** (Accumulation: 20–40)"
    elif risk < 60:
        return "⚪ **HOLD / DO NOTHING** (Neutral: 41–59)"
    elif risk < 80:
        return "🟡 **SELL 5%–10%** of stack (Elevated: 60–79)"
    elif risk < 90:
        return "🟠 **SELL 30%** of stack (High Risk: 80–89)"
    else:
        return "🔴 **SELL 70%** of stack (Extreme Risk: 90–100)"

def send_discord_alert(risk, action):
    payload = {
        "content": f"**Monday BTC Risk Check**\n• Risk Level: **{risk:.2f} / 100**\n• Action: {action}"
    }
    requests.post(DISCORD_WEBHOOK_URL, json=payload, timeout=15).raise_for_status()

if __name__ == "__main__":
    risk = get_btc_risk()
    send_discord_alert(risk, get_action(risk))