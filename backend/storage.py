import json
import os

DATA_FILE = "data.json"


def load_data():

    if not os.path.exists(DATA_FILE):

        return {
            "alerts": [],
            "signals": [],
            "telegram": {}
        }

    try:

        with open(DATA_FILE, "r", encoding="utf-8") as file:

            data = json.load(file)

    except:

        data = {
            "alerts": [],
            "signals": [],
            "telegram": {}
        }

        save_data(data)

        return data

    data.setdefault("alerts", [])
    data.setdefault("signals", [])
    data.setdefault("telegram", {})

    return data


def save_data(data):

    with open(DATA_FILE, "w", encoding="utf-8") as file:

        json.dump(
            data,
            file,
            indent=4,
            ensure_ascii=False
        )


def get_alerts():
    return load_data()["alerts"]


def save_alerts(alerts):

    data = load_data()

    data["alerts"] = alerts

    save_data(data)


def get_signals():
    return load_data()["signals"]


def save_signals(signals):

    data = load_data()

    data["signals"] = signals

    save_data(data)


def get_telegram():

    return load_data()["telegram"]


def save_telegram(telegram):

    data = load_data()

    data["telegram"] = telegram

    save_data(data)