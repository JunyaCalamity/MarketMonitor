from uuid import uuid4

from fastapi import APIRouter, HTTPException

from models import Alert
from storage import get_alerts, save_alerts
from services.telegram import send_message

router = APIRouter()


@router.get("/alerts")
def get_all_alerts():
    return get_alerts()


@router.post("/alerts")
def create_alert(alert: Alert):

    alerts = get_alerts()

    new_alert = {
        "id": str(uuid4()),
        "pair": alert.pair,
        "condition": alert.condition,
        "target": alert.target,
        "status": alert.status
    }

    alerts.append(new_alert)

    save_alerts(alerts)

    return new_alert


@router.put("/alerts/{alert_id}")
def update_alert(alert_id: str, alert: Alert):

    alerts = get_alerts()

    for item in alerts:

        if item["id"] == alert_id:

            item["pair"] = alert.pair
            item["condition"] = alert.condition
            item["target"] = alert.target
            item["status"] = alert.status

            save_alerts(alerts)

            return item

    raise HTTPException(status_code=404, detail="Alert not found")


@router.delete("/alerts/{alert_id}")
def delete_alert(alert_id: str):

    alerts = get_alerts()

    for item in alerts:

        if item["id"] == alert_id:

            alerts.remove(item)

            save_alerts(alerts)

            return {
                "success": True
            }

    raise HTTPException(status_code=404, detail="Alert not found")


@router.get("/telegram/test")
async def telegram_test():

    success = await send_message(
        8164435810,
        "✅ MarketMonitor Telegram integration works!"
    )

    return {
        "success": success
    }