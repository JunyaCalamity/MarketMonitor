from fastapi import APIRouter

from services.binance import prices

router = APIRouter()


@router.get("/prices")
def get_prices():

    return prices