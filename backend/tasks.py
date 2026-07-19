from celery_app import celery

from redis_client import (
    get_json,
    set_json,
)


@celery.task
def save_signal(signal):

    signals = get_json("signals")

    if signals is None:
        signals = []

    signals.insert(
        0,
        signal
    )

    signals = signals[:20]

    set_json(
        "signals",
        signals
    )


@celery.task
def save_alerts(alerts):

    set_json(
        "alerts",
        alerts
    )


@celery.task
def save_telegram(settings):

    set_json(
        "telegram",
        settings
    )


@celery.task
def delete_alert(alert_id):

    alerts = get_json("alerts")

    if alerts is None:
        alerts = []

    alerts = [
        alert
        for alert in alerts
        if alert["id"] != alert_id
    ]

    set_json(
        "alerts",
        alerts
    )


@celery.task
def create_alert(alert):

    alerts = get_json("alerts")

    if alerts is None:
        alerts = []

    alerts.append(alert)

    set_json(
        "alerts",
        alerts
    )


@celery.task
def save_prices(prices):

    set_json(
        "prices",
        prices
    )