from fastapi import FastAPI, Request, HTTPException
from common.logging import setup_logging
from common.tracing import setup_tracing
from common.middleware import request_context_middleware
from .service import check_inventory

app = FastAPI()
app.middleware("http")(request_context_middleware)

logger = setup_logging("inventory-service")
tracer = setup_tracing("inventory-service")

@app.get("/inventory/{item_id}")
async def inventory(item_id: str, request: Request):
    with tracer.start_as_current_span("check_inventory") as span:
        span.set_attribute("item.id", item_id)

        try:
            result = check_inventory(item_id)

            logger.info(
                "Inventory check completed",
                request_id=request.state.request_id,
                item_id=item_id,
                available=result["available"],
                latency_ms=result["latency_ms"]
            )
            return result

        except Exception as e:
            logger.error(
                "Inventory check failed",
                request_id=request.state.request_id,
                item_id=item_id,
                error=str(e),
                error_type=type(e).__name__
            )
            raise HTTPException(status_code=500, detail="Inventory failure")
