"""shop-web: the front service. Checkout calls shop-orders."""

import logging
import os

import requests
from fastapi import FastAPI, HTTPException

from app.telemetry import setup_telemetry

setup_telemetry()
log = logging.getLogger("shop-web")
app = FastAPI(title="shop-web")

ORDERS_URL = os.environ.get("ORDERS_URL", "http://localhost:8001")
ORDERS_TIMEOUT_SECONDS = float(os.environ.get("ORDERS_TIMEOUT_SECONDS", "5"))
SAMPLE_ORDER_ID = 1001


@app.get("/healthz")
def healthz() -> dict:
    return {"status": "ok"}


@app.get("/")
def index() -> dict:
    return {"service": "shop-web", "try": "/checkout"}


@app.get("/checkout")
def checkout() -> dict:
    try:
        reply = requests.get(
            f"{ORDERS_URL}/orders/{SAMPLE_ORDER_ID}", timeout=ORDERS_TIMEOUT_SECONDS
        )
        reply.raise_for_status()
    except requests.RequestException as error:
        log.error("checkout failed: %s", error)
        raise HTTPException(status_code=502, detail="orders service unavailable") from error
    log.info("checkout ok for order %s", SAMPLE_ORDER_ID)
    return {"status": "ok", "order": reply.json()}
