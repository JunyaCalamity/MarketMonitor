import asyncio
import os
from pathlib import Path

import httpx
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

API = f"https://api.telegram.org/bot{BOT_TOKEN}"

last_update_id = 0


async def send_message(chat_id: int | str, text: str):

    if not BOT_TOKEN:
        return {
            "success": False,
            "message": "Telegram bot token is missing."
        }

    try:

        async with httpx.AsyncClient(timeout=15) as client:

            response = await client.post(
                f"{API}/sendMessage",
                json={
                    "chat_id": chat_id,
                    "text": text
                }
            )

        if response.status_code == 200:

            return {
                "success": True,
                "message": "Message sent."
            }

        try:

            error = response.json()["description"]

        except Exception:

            error = response.text

        return {
            "success": False,
            "message": error
        }

    except Exception as e:

        return {
            "success": False,
            "message": str(e)
        }


async def process_updates(updates):

    global last_update_id

    for update in updates:

        last_update_id = max(
            last_update_id,
            update["update_id"] + 1
        )

        message = update.get("message")

        if not message:
            continue

        text = message.get("text", "")

        if text != "/start":
            continue

        chat_id = message["chat"]["id"]

        await send_message(
            chat_id,
            f"""👋 Welcome to MarketMonitor!

Your Telegram Chat ID:

{chat_id}

Copy this Chat ID and paste it into the Telegram Settings on the website.

After saving it, you will receive all MarketMonitor alerts here."""
        )

async def telegram_worker():

    global last_update_id

    if not BOT_TOKEN:

        print("Telegram bot token not found.")

        return

    print("Telegram worker started.")

    while True:

        try:

            async with httpx.AsyncClient(timeout=30) as client:

                response = await client.get(
                    f"{API}/getUpdates",
                    params={
                        "offset": last_update_id,
                        "timeout": 25
                    }
                )

            if response.status_code != 200:

                await asyncio.sleep(2)

                continue

            data = response.json()

            if not data.get("ok"):

                await asyncio.sleep(2)

                continue

            updates = data.get("result", [])

            if updates:

                await process_updates(updates)

        except Exception as e:

            print()

            print("Telegram worker error")

            print(e)

            print("Reconnect in 5 seconds...")

            print()

            await asyncio.sleep(5)