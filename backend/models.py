from pydantic import BaseModel


class Alert(BaseModel):
    pair: str
    condition: str
    target: float
    status: str = "Active"


class Signal(BaseModel):
    pair: str
    signal: str
    price: float
    time: str