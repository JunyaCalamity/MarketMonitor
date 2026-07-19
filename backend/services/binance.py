import asyncio
import json
from datetime import datetime

import websockets

from redis_client import (
    get_json,
)

from tasks import (
    save_signal,
    save_alerts,
    save_prices,
)

from services.telegram import send_message
from routers.ws import clients


prices = {
    "BTCUSDT": {
        "price": 0,
        "volume": 0
    },
    "ETHUSDT": {
        "price": 0,
        "volume": 0
    },
    "SOLUSDT": {
        "price": 0,
        "volume": 0
    }
}


async def broadcast_prices():

    if not clients:
        return

    disconnected = []

    for client in clients:

        try:
            await client.send_json(prices)

        except Exception:
            disconnected.append(client)

    for client in disconnected:
        clients.discard(client)


def load_alerts():

    alerts = get_json("alerts")

    if alerts is None:
        alerts = []

    return alerts


def load_telegram():

    telegram = get_json("telegram")

    if telegram is None:
        telegram = {}

    return telegram


async def check_alerts(symbol, current_price):

    alerts = load_alerts()

    telegram = load_telegram()

    chat_id = telegram.get("chat_id")

    changed = False

    for alert in alerts:

        if alert["status"] == "Triggered":
            continue

        if alert["pair"] != symbol:
            continue

        triggered = False

        if (
            alert["condition"] == "Above"
            and current_price >= alert["target"]
        ):
            triggered = True

        elif (
            alert["condition"] == "Below"
            and current_price <= alert["target"]
        ):
            triggered = True

        if not triggered:
            continue

        alert["status"] = "Triggered"

        save_signal.delay({
            "pair": symbol,
            "signal": f'{alert["condition"]} {alert["target"]}',
            "price": current_price,
            "time": datetime.now().strftime("%d.%m.%Y %H:%M:%S")
        })

        if chat_id:

            result = await send_message(
                chat_id,
                f"""🚨 Alert Triggered

Pair: {symbol}
Condition: {alert["condition"]}
Target: {alert["target"]}
Current Price: {current_price}
Status: Triggered"""
            )

            if not result["success"]:
                print(result["message"])

        print(f"Triggered: {symbol} {current_price}")

        changed = True

    if changed:

        save_alerts.delay(alerts)


async def connect():

    url = "wss://stream.bybit.com/v5/public/spot"

    async with websockets.connect(url) as websocket:

        await websocket.send(json.dumps({

            "op": "subscribe",

            "args": [

                "tickers.BTCUSDT",

                "tickers.ETHUSDT",

                "tickers.SOLUSDT"

            ]

        }))

        print("Connected to Bybit")

        async for message in websocket:

            payload = json.loads(message)

            if "topic" not in payload:
                continue

            if not payload["topic"].startswith("tickers."):
                continue

            data = payload.get("data", {})

            symbol = data.get("symbol")

            if symbol not in prices:
                continue

            prices[symbol]["price"] = float(
                data.get("lastPrice", 0)
            )

            prices[symbol]["volume"] = float(
                data.get("volume24h", 0)
            )

            save_prices.delay(prices)

            await check_alerts(
                symbol,
                prices[symbol]["price"]
            )

            await broadcast_prices()


async def binance_worker():

    while True:

        try:

            await connect()

        except Exception as e:

            print()
            print("Market data disconnected")
            print(e)
            print("Reconnect in 5 seconds...")
            print()

            await asyncio.sleep(5)