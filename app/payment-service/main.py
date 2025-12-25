from fastapi import FastAPI, Request, HTTPException
from common.logging import setup_logging
from common.tracing import setup_tracing
from common.middleware import request_context_middleware
from .service import authorize_payment

app = FastAPI()
app.middleware("http")(request_context_middleware)

logger = setup_logging("payment-service")
tracer = setup_tracing("payment-service")

@app.post("/pay/{order_id}")
async def pay(order_id: str, request: Request):
    with tracer.start_as_current_span("authorize_payment") as span:
        span.set_attribute("order.id", order_id)

        try:
            result = await authorize_payment(order_id, "item-123")

            logger.info(
                "Payment authorized",
                request_id=request.state.request_id,
                order_id=order_id,
                latency_ms=result["latency_ms"]
            )
            return result

        except TimeoutError:
            logger.error(
                "Payment timeout",
                request_id=request.state.request_id,
                order_id=order_id,
                error_code="PAYMENT_TIMEOUT",
                retryable=True
            )
            raise HTTPException(status_code=504, detail="Payment timeout")

        except Exception as e:
            logger.error(
                "Payment failed",
                request_id=request.state.request_id,
                order_id=order_id,
                error=str(e)
            )
            raise HTTPException(status_code=500, detail="Payment failure")
