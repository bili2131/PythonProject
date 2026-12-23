from pathlib import Path

import pandas as pd

from analytics import charts
from analytics.data_analyzer import DataAnalyzer

EXPORTS_DIR = Path(__file__).parent.parent / "exports"


class ReportGenerator:
    @property
    def analyzer(self) -> DataAnalyzer:
        return DataAnalyzer()

    def summary(self) -> dict:
        return self.analyzer.summary()

    def top_products(self, n: int = 5) -> dict:
        analyzer = self.analyzer
        return {"by_quantity": analyzer.top_products(n),
                "by_revenue": analyzer.top_revenue_products(n)}

    def monthly_sales(self) -> list[dict]:
        return self.analyzer.monthly_sales()

    def categories(self) -> list[dict]:
        return self.analyzer.sales_by_category()

    def low_stock(self) -> list[dict]:
        return self.analyzer.low_stock()

    def create_charts(self) -> list[str]:
        return [str(path) for path in charts.create_all_charts()]

    # ---------- Export ----------

    @staticmethod
    def _write_csv(rows: list[dict] | pd.DataFrame, name: str) -> Path | None:
        table = pd.DataFrame(rows)
        if table.empty:
            return None
        EXPORTS_DIR.mkdir(exist_ok=True)
        path = EXPORTS_DIR / f"{name}.csv"
        table.to_csv(path, index=False, encoding="utf-8-sig")
        return path

    def export_products_csv(self) -> Path | None:
        return self._write_csv(self.analyzer.products, "products")

    def export_sales_reports_csv(self) -> list[Path]:
        analyzer = self.analyzer
        paths = [self._write_csv(analyzer.top_revenue_products(100), "sales_by_product"),
                 self._write_csv(analyzer.monthly_sales(), "monthly_sales"),
                 self._write_csv(analyzer.sales_by_category(), "sales_by_category")]
        return [path for path in paths if path is not None]

    def export_orders_excel(self) -> Path | None:
        analyzer = self.analyzer
        if analyzer.orders.empty:
            return None
        EXPORTS_DIR.mkdir(exist_ok=True)
        path = EXPORTS_DIR / "orders.xlsx"
        with pd.ExcelWriter(path) as writer:
            analyzer.orders.to_excel(writer, sheet_name="Orders", index=False)
            analyzer.sales.to_excel(writer, sheet_name="Sold Items", index=False)
        return path