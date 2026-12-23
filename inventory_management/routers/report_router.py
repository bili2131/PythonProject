from fastapi import APIRouter, Query

from services.report_service import ReportGenerator

router = APIRouter(prefix="/reports", tags=["Reports"])
reports = ReportGenerator()


@router.get("/summary")
def get_summary():
    return reports.summary()


@router.get("/top-products")
def get_top_products(n: int = Query(default=5, ge=1)):
    return reports.top_products(n)


@router.get("/monthly-sales")
def get_monthly_sales():
    return reports.monthly_sales()


@router.get("/categories")
def get_categories():
    return reports.categories()


@router.get("/low-stock")
def get_low_stock():
    return reports.low_stock()


@router.post("/charts")
def create_charts():
    files = reports.create_charts()
    if not files:
        return {"message": "No sales data to create charts", "files": []}
    return {"message": "Charts created", "files": files}


@router.post("/export")
def export_reports():
    paths = [reports.export_products_csv(), reports.export_orders_excel(),
             *reports.export_sales_reports_csv()]
    files = [str(path) for path in paths if path is not None]
    if not files:
        return {"message": "No data to export", "files": []}
    return {"message": "Files exported", "files": files}