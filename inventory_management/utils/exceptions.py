class ProductNotFoundError(Exception):
    """המוצר לא קיים"""


class CustomerNotFoundError(Exception):
    """הלקוח לא קיים"""


class OrderNotFoundError(Exception):
    """ההזמנה לא קיימת"""


class InsufficientStockError(Exception):
    """אין מספיק מלאי"""


class InvalidOrderStatusError(Exception):
    """שינוי סטטוס לא הגיוני"""


class ConflictError(Exception):
    """התנגשות: מייל שכבר קיים, או מחיקה של משהו שיש לו הזמנות"""