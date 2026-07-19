from fastapi import APIRouter

from models import Signal
from storage import get_signals, save_signals

router = APIRouter()


@router.get("/signals")
def signals():
    return get_signals()


@router.post("/signals")
def add_signal(signal: Signal):

    signals = get_signals()

    signals.insert(0, signal.model_dump())

    if len(signals) > 20:

        signals.pop()

    save_signals(signals)

    return signal