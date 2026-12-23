from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from analytics.data_analyzer import DataAnalyzer

CHARTS_DIR = Path(__file__).parent.parent / "exports" / "charts"


def _save(fig, name: str) -> Path:
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    path = CHARTS_DIR / f"{name}.png"
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
    return path


def top_products_chart(analyzer: DataAnalyzer) -> Path | None:
    data = analyzer.top_products()
    if not data:
        return None
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar([row["product"] for row in data], [row["quantity"] for row in data])
    ax.set_title("Top Selling Products")
    ax.set_xlabel("Product")
    ax.set_ylabel("Units sold")
    return _save(fig, "top_products")


def monthly_sales_chart(analyzer: DataAnalyzer) -> Path | None:
    data = analyzer.monthly_sales()
    if not data:
        return None
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot([row["month"] for row in data], [row["sales"] for row in data], marker="o")
    ax.set_title("Sales by Month")
    ax.set_xlabel("Month")
    ax.set_ylabel("Sales")
    return _save(fig, "monthly_sales")


def categories_chart(analyzer: DataAnalyzer) -> Path | None:
    data = analyzer.sales_by_category()
    if not data:
        return None
    fig, ax = plt.subplots(figsize=(7, 7))
    ax.pie([row["sales"] for row in data], labels=[row["category"] for row in data],
           autopct="%1.1f%%")
    ax.set_title("Sales by Category")
    return _save(fig, "sales_by_category")


def create_all_charts() -> list[Path]:
    analyzer = DataAnalyzer()
    paths = [top_products_chart(analyzer), monthly_sales_chart(analyzer),
             categories_chart(analyzer)]
    return [path for path in paths if path is not None]