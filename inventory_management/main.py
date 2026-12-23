from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from database.database_setup import create_tables
from routers import (customer_router, import_router, inventory_router, order_router,
                     product_router, report_router)
from utils.exceptions import (ConflictError, CustomerNotFoundError, InsufficientStockError,
                              InvalidOrderStatusError, OrderNotFoundError, ProductNotFoundError)
from utils.logger import get_logger

logger = get_logger("app")

ERROR_CODES = {
    ProductNotFoundError: 404,
    CustomerNotFoundError: 404,
    OrderNotFoundError: 404,
    InsufficientStockError: 409,
    InvalidOrderStatusError: 409,
    ConflictError: 409,
    FileNotFoundError: 404,
    ValueError: 400,
}

create_tables()
app = FastAPI(title="Inventory & Order Management System")

for module in (product_router, customer_router, inventory_router, order_router, report_router,
               import_router):
    app.include_router(module.router)


def handle_error(request: Request, error: Exception) -> JSONResponse:
    code = next(code for kind, code in ERROR_CODES.items() if isinstance(error, kind))
    logger.warning(f"{request.method} {request.url.path} -> {code}: {error}")
    return JSONResponse(status_code=code, content={"detail": str(error)})


def handle_unexpected_error(request: Request, error: Exception) -> JSONResponse:
    logger.exception(f"Unexpected error in {request.method} {request.url.path}")
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


for error_type in ERROR_CODES:
    app.add_exception_handler(error_type, handle_error)
app.add_exception_handler(Exception, handle_unexpected_error)

logger.info("Server started")