"""shop-orders: the back service. It returns made-up orders from memory."""

import logging
import os
import random
import threading
import time

from fastapi import FastAPI, HTTPException

from app import faults
from app.telemetry import setup_telemetry

setup_telemetry()
log = logging.getLogger("shop-orders")
app = FastAPI(title="shop-orders")

# Fault settings (story 1.5). The faults do nothing unless FAULT names one.
SLOW_SECONDS = 3.0
ERROR_RATE = 0.5
CRASH_AFTER_SECONDS = 20.0
LEAK_CHUNK_BYTES = 10 * 1024 * 1024
LEAK_EVERY_SECONDS = 2.0

# Replaced in tests.
sleep = time.sleep
chance = random.random
leaked: list[bytearray] = []


def crash_check(exit_process=os._exit) -> None:
    """Exit the process if the crash fault is still on."""
    if faults.active() == "crash-loop":
        log.critical("lost connection to the order store, exiting")
        exit_process(1)


def leak_step() -> bool:
    """Hold on to a bit more memory while the leak fault is on. False when it is over."""
    if faults.active() != "memory-pressure":
        leaked.clear()
        return False
    leaked.append(bytearray(b"\x01") * LEAK_CHUNK_BYTES)
    return True


def _leak_loop() -> None:
    while leak_step():
        sleep(LEAK_EVERY_SECONDS)


def start_faults() -> None:
    """Start the background parts of the faults that need them. Nothing runs with no fault."""
    name = faults.active()
    if name == "crash-loop":
        timer = threading.Timer(CRASH_AFTER_SECONDS, crash_check)
        timer.daemon = True
        timer.start()
    elif name == "memory-pressure":
        threading.Thread(target=_leak_loop, daemon=True).start()


start_faults()


def make_order(order_id: int) -> dict:
    """Build a made-up order. Ids 1000 to 1999 exist."""
    return {
        "id": order_id,
        "item": f"widget-{order_id % 10}",
        "quantity": 1 + order_id % 3,
        "total": round(9.99 * (1 + order_id % 3), 2),
    }


@app.get("/healthz")
def healthz() -> dict:
    return {"status": "ok"}


@app.get("/orders/{order_id}")
def get_order(order_id: int) -> dict:
    fault = faults.active()
    if fault == "slow-dependency":
        sleep(SLOW_SECONDS)
    elif fault == "error-spike" and chance() < ERROR_RATE:
        log.error("order store error while reading order %s", order_id)
        raise HTTPException(status_code=500, detail="order store error")
    if not 1000 <= order_id <= 1999:
        log.warning("order %s not found", order_id)
        raise HTTPException(status_code=404, detail="order not found")
    log.info("returning order %s", order_id)
    return make_order(order_id)
