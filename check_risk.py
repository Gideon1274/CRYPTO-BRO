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


def send_discord_alert(btc_risk: float, eth_risk: float, now_pht: datetime, label: str = "Scheduled Risk Check"):
    timestamp = now_pht.strftime("%Y-%m-%d %H:%M PHT")
    payload = {
        "content": (
            f"**{label}** (`{timestamp}`)\n"
            f"• **BTC:** {btc_risk:.2f} / 100\n"
            f"• **ETH:** {eth_risk:.2f} / 100"
        )
    }
    requests.post(DISCORD_WEBHOOK_URL, json=payload, timeout=15).raise_for_status()


def run_check(api: AlphaSquared, label: str = "Scheduled Risk Check"):
    try:
        btc_risk = float(api.get_current_risk("BTC"))
        eth_risk = float(api.get_current_risk("ETH"))
        now = datetime.now(PHT)
        send_discord_alert(btc_risk, eth_risk, now, label=label)
        print(f"Sent alert ({label}) at {now.strftime('%Y-%m-%d %H:%M:%S PHT')}")
    except Exception as e:
        print(f"Error during check ({label}): {e}")
        time.sleep(60)


def seconds_until_next_run(now_pht: datetime) -> tuple[float, datetime]:
    today = now_pht.date()
    candidates = [
        datetime(today.year, today.month, today.day, h, 0, 0, tzinfo=PHT)
        for h in TARGET_HOURS
    ]
    tomorrow = today + timedelta(days=1)
    candidates.append(datetime(tomorrow.year, tomorrow.month, tomorrow.day, 0, 0, 0, tzinfo=PHT))

    next_run = min(dt for dt in candidates if dt > now_pht)
    return (next_run - now_pht).total_seconds(), next_run


if __name__ == "__main__":
    api = AlphaSquared(ALPHASQUARED_API_KEY)

    # Ping immediately on startup
    run_check(api, label="Startup Risk Check")

    print("Scheduler started. Waiting for 00:00, 06:00, 12:00, 18:00 PHT...")
    while True:
        now = datetime.now(PHT)
        wait_secs, next_run = seconds_until_next_run(now)
        print(f"Next ping at {next_run.strftime('%Y-%m-%d %H:%M:%S PHT')} (in {wait_secs / 60:.1f} min)")
        time.sleep(wait_secs)

        run_check(api, label="Scheduled Risk Check")
