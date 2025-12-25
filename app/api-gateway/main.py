from fastapi import FastAPI, Request, HTTPException
import httpx
from common.logging import setup_logging
from common.tracing import setup_tracing
from common.middleware import request_context_middleware

PAYMENT_URL = "http://localhost:8001"

app = FastAPI()
app.middleware("http")(request_context_middleware)

logger = setup_logging("api-gateway")
tracer = setup_tracing("api-gateway")

@app.post("/checkout/{order_id}")
async def checkout(order_id: str, request: Request):
    with tracer.start_as_current_span("checkout") as span:
        span.set_attribute("order.id", order_id)

        logger.info(
            "Checkout initiated",
            request_id=request.state.request_id,
            order_id=order_id
        )

        try:
            async with httpx.AsyncClient() as client:
                resp = await client.post(f"{PAYMENT_URL}/pay/{order_id}")
                resp.raise_for_status()

            logger.info(
                "Checkout completed",
                request_id=request.state.request_id,
                order_id=order_id
            )
            return {"status": "SUCCESS"}

        except Exception as e:
            logger.error(
                "Checkout failed",
                request_id=request.state.request_id,
                order_id=order_id,
                error=str(e)
             )
            raise HTTPException(status_code=500, detail="Checkout failure")
