import random
import time
import httpx

INVENTORY_URL = "http://localhost:8002"

async def authorize_payment(order_id: str, item_id: str):
    latency = random.randint(100, 400)
    time.sleep(latency / 1000)

    if random.random() < 0.1:
        raise TimeoutError("Payment gateway timeout")

    async with httpx.AsyncClient() as client:
        inv = await client.get(f"{INVENTORY_URL}/inventory/{item_id}")
        inv.raise_for_status()

    return {
        "order_id": order_id,
        "status": "AUTHORIZED",
        "latency_ms": latency
    }
