from fastapi import APIRouter

from models import Signal
from redis_client import (
    get_json,
    set_json,
)

router = APIRouter()


def load_signals():

    signals = get_json("signals")

    if signals is None:
        signals = []

    return signals


@router.get("/signals")
def signals():

    return load_signals()


@router.post("/signals")
def add_signal(signal: Signal):

    signals = load_signals()

    signals.insert(
        0,
        signal.model_dump()
    )

    signals = signals[:20]

    set_json(
        "signals",
        signals
    )

    return signal