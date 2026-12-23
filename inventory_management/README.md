# מערכת לניהול מלאי והזמנות
## Inventory & Order Management System
**בילי כהן **

## תיאור המערכת
מערכת Backend בפייתון לניהול עסק קטן: מוצרים, לקוחות, הזמנות ומלאי, כולל דוחות, גרפים וייבוא וייצוא של קבצים.
המערכת בנויה בשכבות: מסד נתונים SQLite, מחלקות (OOP), שירותים עם הלוגיקה העסקית ו-API ב-FastAPI.

## מטרת המערכת
לאפשר לבעל העסק לנהל את המלאי וההזמנות במקום אחד, לשמור על נתונים תקינים, ולקבל תמונת מצב של המכירות.

## יכולות מרכזיות
- **מוצרים:** הוספה, הצגה, עדכון ומחיקה, חיפוש לפי שם, סינון לפי קטגוריה וטווח מחירים, מיון לפי מחיר או כמות, ומוצרים במלאי נמוך.
- **לקוחות:** הוספה, הצגה, עדכון ומחיקה, חיפוש לפי שם, בדיקת תקינות וייחודיות של המייל, והצגת ההזמנות של לקוח.
- **הזמנות:** הזמנה עם כמה מוצרים, חישוב הסכום בשרת, שמירת המחיר בזמן ההזמנה, עדכון סטטוס לפי סדר הגיוני, ביטול, וסינון לפי סטטוס ותאריך.
- **מלאי:** הוספה והפחתה, מוצרים שאזלו, ומוצרים מתחת למינימום. כל שינוי נרשם בהיסטוריית התנועות.
- **דוחות:** סך המכירות, מספר ההזמנות לפי סטטוס, המוצרים הנמכרים ביותר וברווחיות הגבוהה ביותר, מכירות לפי חודש וקטגוריה, ממוצע וחציון של הזמנה.
- **גרפים:** המוצרים הנמכרים ביותר (עמודות), מכירות לפי חודשים (קו), והתפלגות לפי קטגוריות (עוגה).
- **קבצים:** ייבוא מוצרים מ-CSV ולקוחות מ-JSON, וייצוא מוצרים ודוחות ל-CSV והזמנות ל-Excel.

### כללי המערכת
- אין מחיר או כמות שליליים, ואין שני לקוחות עם אותו מייל.
- אי אפשר להזמין מוצר שלא קיים, ללקוח שלא קיים, או יותר ממה שיש במלאי.
- יצירת הזמנה מורידה מהמלאי, וביטול מחזיר אליו. שתי הפעולות מתבצעות ב-Transaction.
- אי אפשר לבטל הזמנה שנמסרה.
- אי אפשר למחוק מוצר שיש לו הזמנה פעילה, או לקוח שיש לו הזמנות.

### מעברי סטטוס מותרים
```text
PENDING -> CONFIRMED -> SHIPPED -> DELIVERED
   |           |           |
   +-----------+-----------+--> CANCELLED
```

## מבנה התיקיות
```text
inventory_management/
├── main.py                 # הפעלת השרת וטיפול בשגיאות
├── database/               # חיבור למסד, יצירת טבלאות ושאילתות SQL
├── models/                 # מחלקות: Product, Customer, Order, OrderItem, InventoryTransaction
├── schemas/                # מודלים של Pydantic לבקשות ולתגובות
├── services/               # לוגיקה עסקית: ProductService, CustomerService, OrderManager,
│                           #   InventoryManager, ReportGenerator, DataImporter
├── routers/                # ה-Endpoints של ה-API
├── utils/                  # בדיקות תקינות, חריגות ולוגים
├── analytics/              # ניתוח נתונים (Pandas, NumPy) וגרפים (Matplotlib)
├── data/                   # מסד הנתונים וקובצי נתונים לדוגמה
├── exports/                # קבצים שהמערכת מייצאת, וגרפים בתיקייה charts
├── logs/                   # app.log
├── requirements.txt
└── README.md
```

## טכנולוגיות וספריות
- Python 3
- FastAPI, Uvicorn, Pydantic
- SQLite (sqlite3)
- Pandas, NumPy, Matplotlib, openpyxl
- ספריות מובנות: csv, json, re, logging, datetime, enum, collections

## הוראות התקנה
```bash
python -m pip install -r requirements.txt
```

## הוראות הפעלה
מתוך התיקייה `inventory_management`:
```bash
python -m uvicorn main:app --reload
```
ליצירת הזמנות לדוגמה לאורך כמה חודשים (לגרפים), הרצה חד-פעמית:
```bash
python create_sample_orders.py
```
הטבלאות נוצרות אוטומטית בהפעלה הראשונה.
תיעוד ה-API ובדיקה שלו ב-Swagger: http://127.0.0.1:8000/docs

## Endpoints מרכזיים

| Method | Endpoint | פעולה |
|---|---|---|
| GET | /products | כל המוצרים |
| GET | /products/{product_id} | מוצר לפי ID |
| POST | /products | הוספת מוצר |
| PUT | /products/{product_id} | עדכון מוצר |
| DELETE | /products/{product_id} | מחיקת מוצר |
| GET | /products/search | חיפוש, סינון ומיון |
| GET | /products/low-stock | מוצרים במלאי נמוך |
| GET | /customers | כל הלקוחות, עם חיפוש לפי שם |
| GET | /customers/{customer_id} | לקוח לפי ID |
| POST | /customers | הוספת לקוח |
| PUT | /customers/{customer_id} | עדכון לקוח |
| DELETE | /customers/{customer_id} | מחיקת לקוח |
| GET | /customers/{customer_id}/orders | ההזמנות של לקוח |
| GET | /orders | כל ההזמנות, עם סינון לפי סטטוס ותאריך |
| GET | /orders/{order_id} | הזמנה לפי ID |
| POST | /orders | יצירת הזמנה |
| PATCH | /orders/{order_id}/status | עדכון סטטוס |
| POST | /orders/{order_id}/cancel | ביטול הזמנה |
| GET | /inventory | מצב המלאי |
| GET | /inventory/out-of-stock | מוצרים שאזלו |
| POST | /inventory/{product_id}/add | הוספת מלאי |
| POST | /inventory/{product_id}/remove | הפחתת מלאי |
| GET | /inventory/transactions | היסטוריית תנועות |
| GET | /reports/summary | סיכום נתוני העסק |
| GET | /reports/top-products | המוצרים הנמכרים ביותר |
| GET | /reports/monthly-sales | מכירות לפי חודשים |
| GET | /reports/categories | מכירות לפי קטגוריות |
| GET | /reports/low-stock | מוצרים במלאי נמוך |
| POST | /reports/charts | הפקת הגרפים |
| POST | /reports/export | ייצוא לקובצי CSV ו-Excel |
| POST | /import/products | ייבוא מוצרים מ-CSV |
| POST | /import/customers | ייבוא לקוחות מ-JSON |

### קודי תגובה
200 הצלחה, 201 נוצר, 204 נמחק, 400 נתונים לא תקינים, 404 לא נמצא, 409 התנגשות (מלאי חסר, מייל קיים, סטטוס לא מותר), 422 קלט שלא עבר את בדיקת Pydantic.

## דוגמאות לבקשות API

**הוספת מוצר** – `POST /products`
```json
{
  "name": "Pen",
  "description": "Blue pen",
  "category": "Office",
  "price": 5.5,
  "quantity": 100,
  "minimum_stock": 10
}
```

**הוספת לקוח** – `POST /customers`
```json
{
  "full_name": "Sara Levi",
  "email": "sara@gmail.com",
  "phone": "0501234567"
}
```

**יצירת הזמנה** – `POST /orders`
```json
{
  "customer_id": 1,
  "items": [
    {"product_id": 1, "quantity": 2},
    {"product_id": 2, "quantity": 1}
  ]
}
```

**עדכון סטטוס** – `PATCH /orders/1/status`
```json
{"status": "CONFIRMED"}
```

**הוספת מלאי** – `POST /inventory/1/add`
```json
{"quantity": 20, "description": "New delivery"}
```

**חיפוש מוצרים** – `GET /products/search?category=Office&min_price=5&sort_by=price`