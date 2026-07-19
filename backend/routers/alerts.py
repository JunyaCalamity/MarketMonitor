from uuid import uuid4

from fastapi import APIRouter, HTTPException

from models import Alert
from redis_client import (
    get_json,
    set_json,
)
from services.telegram import send_message

router = APIRouter()


def load_alerts():

    alerts = get_json("alerts")

    if alerts is None:
        alerts = []

    return alerts


@router.get("/alerts")
def get_all_alerts():

    return load_alerts()


@router.post("/alerts")
def create_alert(alert: Alert):

    alerts = load_alerts()

    new_alert = {
        "id": str(uuid4()),
        "pair": alert.pair,
        "condition": alert.condition,
        "target": alert.target,
        "status": alert.status
    }

    alerts.append(new_alert)

    set_json(
        "alerts",
        alerts
    )

    return new_alert


@router.put("/alerts/{alert_id}")
def update_alert(
    alert_id: str,
    alert: Alert
):

    alerts = load_alerts()

    for item in alerts:

        if item["id"] == alert_id:

            item["pair"] = alert.pair
            item["condition"] = alert.condition
            item["target"] = alert.target
            item["status"] = alert.status

            set_json(
                "alerts",
                alerts
            )

            return item

    raise HTTPException(
        status_code=404,
        detail="Alert not found"
    )


@router.delete("/alerts/{alert_id}")
def delete_alert(alert_id: str):

    alerts = load_alerts()

    for item in alerts:

        if item["id"] == alert_id:

            alerts.remove(item)

            set_json(
                "alerts",
                alerts
            )

            return {
                "success": True
            }

    raise HTTPException(
        status_code=404,
        detail="Alert not found"
    )


@router.get("/telegram/test")
async def telegram_test():

    result = await send_message(
        8164435810,
        "✅ MarketMonitor Telegram integration works!"
    )

    return result