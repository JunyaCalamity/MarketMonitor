from fastapi import APIRouter
from pydantic import BaseModel

from storage import get_telegram, save_telegram
from services.telegram import send_message

router = APIRouter()


class TelegramSettings(BaseModel):
    chat_id: str


@router.get("/telegram")
def get_settings():

    return get_telegram()


@router.post("/telegram")
async def save_settings(settings: TelegramSettings):

    chat_id = settings.chat_id.strip()

    save_telegram({
        "chat_id": chat_id
    })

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