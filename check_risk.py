import os
import time
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import requests
from alphasquared import AlphaSquared

DISCORD_WEBHOOK_URL = os.environ["DISCORD_WEBHOOK_URL"]
ALPHASQUARED_API_KEY = os.environ["ALPHASQUARED_API_KEY"]

PHT = ZoneInfo("Asia/Manila")
TARGET_HOURS = [0, 6, 12, 18]  # 0000 (2400), 0600, 1200, 1800 PHT


def send_discord_alert(btc_risk: float, eth_risk: float, now_pht: datetime):
    timestamp = now_pht.strftime("%Y-%m-%d %H:%M PHT")
    payload = {
        "content": (
            f"**Scheduled Risk Check** (`{timestamp}`)\n"
            f"• **BTC:** {btc_risk:.2f} / 100\n"
            f"• **ETH:** {eth_risk:.2f} / 100"
        )
    }
    requests.post(DISCORD_WEBHOOK_URL, json=payload, timeout=15).raise_for_status()


def seconds_until_next_run(now_pht: datetime) -> tuple[float, datetime]:
    today = now_pht.date()
    candidates = [
        datetime(today.year, today.month, today.day, h, 0, 0, tzinfo=PHT)
        for h in TARGET_HOURS
    ]
    # Add tomorrow's 00:00 in case we're past 18:00 today
    tomorrow = today + timedelta(days=1)
    candidates.append(datetime(tomorrow.year, tomorrow.month, tomorrow.day, 0, 0, 0, tzinfo=PHT))

    next_run = min(dt for dt in candidates if dt > now_pht)
    return (next_run - now_pht).total_seconds(), next_run


if __name__ == "__main__":
    api = AlphaSquared(ALPHASQUARED_API_KEY)
    print("Scheduler started. Waiting for 00:00, 06:00, 12:00, 18:00 PHT...")

    while True:
        now = datetime.now(PHT)
        wait_secs, next_run = seconds_until_next_run(now)
        print(f"Next ping at {next_run.strftime('%Y-%m-%d %H:%M:%S PHT')} (in {wait_secs / 60:.1f} min)")
        time.sleep(wait_secs)

        try:
            btc_risk = float(api.get_current_risk("BTC"))
            eth_risk = float(api.get_current_risk("ETH"))
            send_discord_alert(btc_risk, eth_risk, datetime.now(PHT))
            print(f"Sent alert at {datetime.now(PHT).strftime('%Y-%m-%d %H:%M:%S PHT')}")
        except Exception as e:
            print(f"Error during scheduled check: {e}")
            # Brief pause so it doesn't spam retries on the same timestamp
            time.sleep(60)
