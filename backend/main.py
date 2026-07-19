import asyncio
from pathlib import Path

from dotenv import load_dotenv

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import Request

from routers.alerts import router as alerts_router
from routers.signals import router as signals_router
from routers.prices import router as prices_router
from routers.ws import router as ws_router
from routers.telegram import router as telegram_router

from services.binance import binance_worker
from services.telegram import telegram_worker


load_dotenv(Path(__file__).parent / ".env")

app = FastAPI(
    title="Market Monitor API",
    version="1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = Path(__file__).parent

templates = Jinja2Templates(directory=BASE_DIR / "templates")

app.mount(
    "/static",
    StaticFiles(directory=BASE_DIR / "static"),
    name="static"
)

app.include_router(alerts_router)
app.include_router(signals_router)
app.include_router(prices_router)
app.include_router(ws_router)
app.include_router(telegram_router)


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request
        }
    )


@app.get("/status")
def status():
    return {
        "status": "online"
    }


@app.on_event("startup")
async def startup_event():

    asyncio.create_task(
        binance_worker()
    )

    asyncio.create_task(
        telegram_worker()
    )