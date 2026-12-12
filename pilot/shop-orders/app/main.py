"""shop-orders: the back service. It returns made-up orders from memory."""

import logging

from fastapi import FastAPI, HTTPException

from app.telemetry import setup_telemetry

setup_telemetry()
log = logging.getLogger("shop-orders")
app = FastAPI(title="shop-orders")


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
    if not 1000 <= order_id <= 1999:
        log.warning("order %s not found", order_id)
        raise HTTPException(status_code=404, detail="order not found")
    log.info("returning order %s", order_id)
    return make_order(order_id)
