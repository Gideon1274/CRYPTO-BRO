import os
import requests
from alphasquared import AlphaSquared

DISCORD_WEBHOOK_URL = os.environ["DISCORD_WEBHOOK_URL"]
ALPHASQUARED_API_KEY = os.environ["ALPHASQUARED_API_KEY"]

def send_discord_alert(btc_risk, eth_risk):
    payload = {
        "content": (
            f"**Daily Risk Check**\n"
            f"• **BTC:** {btc_risk:.2f} / 100\n"
            f"• **ETH:** {eth_risk:.2f} / 100"
        )
    }
    requests.post(DISCORD_WEBHOOK_URL, json=payload, timeout=15).raise_for_status()

if __name__ == "__main__":
    api = AlphaSquared(ALPHASQUARED_API_KEY)
    btc_risk = float(api.get_current_risk("BTC"))
    eth_risk = float(api.get_current_risk("ETH"))
    send_discord_alert(btc_risk, eth_risk)
