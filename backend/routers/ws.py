from fastapi import APIRouter
from fastapi import WebSocket
from fastapi import WebSocketDisconnect

router = APIRouter()

clients = set()


@router.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):

    await ws.accept()

    clients.add(ws)

    try:

        while True:

            await ws.receive_text()

    except WebSocketDisconnect:

        clients.discard(ws)