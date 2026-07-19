from fastapi import APIRouter
from pydantic import BaseModel

from redis_client import (
    get_json,
    set_json,
)
from services.telegram import send_message

router = APIRouter()


class TelegramSettings(BaseModel):

    chat_id: str


def load_settings():

    settings = get_json("telegram")

    if settings is None:
        settings = {}

    return settings


@router.get("/telegram")
def get_settings():

    return load_settings()


@router.post("/telegram")
async def save_settings(
    settings: TelegramSettings
):

    chat_id = settings.chat_id.strip()

    telegram = {
        "chat_id": chat_id
    }

    set_json(
        "telegram",
        telegram
    )

    result = await send_message(
        chat_id,
        "✅ Telegram connected successfully!\n\nMarketMonitor is ready to send alerts."
    )

    if not result["success"]:

        return {
            "success": False,
            "message": result["message"]
        }

    return {
        "success": True,
        "message": "Telegram connected successfully."
    }