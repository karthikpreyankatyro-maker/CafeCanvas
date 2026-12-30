
import os
import sqlite3


# ==========================================
# 1. DATABASE CONFIGURATION
# ==========================================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATABASE_PATH = os.path.join(
    BASE_DIR,
    "database",
    "cafecanvas.db"
)


def get_connection():

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    return connection


# ==========================================
# 2. FILTER OPTIONS
# ==========================================

def get_filter_options():

    connection = get_connection()

    try:

        months = connection.execute("""
            SELECT DISTINCT
                SUBSTR(transaction_date, 1, 7) AS month
            FROM sales
            WHERE transaction_date IS NOT NULL
              AND TRIM(transaction_date) != ''
            ORDER BY month
        """).fetchall()

        locations = connection.execute("""
            SELECT DISTINCT TRIM(location) AS location
            FROM sales
            WHERE location IS NOT NULL
              AND TRIM(location) != ''
            ORDER BY location
        """).fetchall()

        payment_methods = connection.execute("""
            SELECT DISTINCT TRIM(payment_method) AS payment_method
            FROM sales
            WHERE payment_method IS NOT NULL
              AND TRIM(payment_method) != ''
            ORDER BY payment_method
        """).fetchall()

        return {
            "months": [row["month"] for row in months],
            "locations": [row["location"] for row in locations],
            "payment_methods": [
                row["payment_method"]
                for row in payment_methods
            ]
        }

    finally:
        connection.close()


# ==========================================
# 3. SALES BY ITEM
# ==========================================

def sales_by_item():

    connection = get_connection()

    try:

        rows = connection.execute("""
            SELECT
                item,
                SUM(calculated_sales) AS sales
            FROM sales
            WHERE item IS NOT NULL
              AND TRIM(item) != ''
              AND calculated_sales IS NOT NULL
            GROUP BY item
            ORDER BY sales DESC
        """).fetchall()

        return [
            {
                "item": row["item"],
                "sales": round(float(row["sales"]), 2)
            }
            for row in rows
        ]

    finally:
        connection.close()


# ==========================================
# 4. SALES BY PAYMENT METHOD
# ==========================================

def sales_by_payment():

    connection = get_connection()

    try:

        rows = connection.execute("""
            SELECT
                payment_method,
                SUM(calculated_sales) AS sales
            FROM sales
            WHERE payment_method IS NOT NULL
              AND TRIM(payment_method) != ''
              AND calculated_sales IS NOT NULL
            GROUP BY payment_method
            ORDER BY sales DESC
        """).fetchall()

        return [
            {
                "payment_method": row["payment_method"],
                "sales": round(float(row["sales"]), 2)
            }
            for row in rows
        ]

    finally:
        connection.close()


# ==========================================
# 5. SALES BY LOCATION
# ==========================================

def sales_by_location():

    connection = get_connection()

    try:

        rows = connection.execute("""
            SELECT
                location,
                SUM(calculated_sales) AS sales
            FROM sales
            WHERE location IS NOT NULL
              AND TRIM(location) != ''
              AND calculated_sales IS NOT NULL
            GROUP BY location
            ORDER BY sales DESC
        """).fetchall()

        return [
            {
                "location": row["location"],
                "sales": round(float(row["sales"]), 2)
            }
            for row in rows
        ]

    finally:
        connection.close()


# ==========================================
# 6. MONTHLY SALES TREND
# ==========================================

def monthly_sales_trend():

    connection = get_connection()

    try:

        rows = connection.execute("""
            SELECT
                SUBSTR(transaction_date, 1, 7) AS month,
                SUM(calculated_sales) AS sales
            FROM sales
            WHERE transaction_date IS NOT NULL
              AND calculated_sales IS NOT NULL
            GROUP BY month
            ORDER BY month
        """).fetchall()

        return [
            {
                "month": row["month"],
                "sales": round(float(row["sales"]), 2)
            }
            for row in rows
        ]

    finally:
        connection.close()


# ==========================================
# 7. TOP-SELLING ITEM
# ==========================================

def top_selling_item():

    connection = get_connection()

    try:

        row = connection.execute("""
            SELECT
                item,
                SUM(calculated_sales) AS sales
            FROM sales
            WHERE item IS NOT NULL
              AND TRIM(item) != ''
              AND calculated_sales IS NOT NULL
            GROUP BY item
            ORDER BY sales DESC
            LIMIT 1
        """).fetchone()

        if row is None:
            return None

        return {
            "item": row["item"],
            "sales": round(float(row["sales"]), 2)
        }

    finally:
        connection.close()


# ==========================================
# 8. SALES STUDIO ANALYTICS
# ==========================================

def get_sales_studio_data(
    month=None,
    location=None,
    payment_method=None
):

    connection = get_connection()

    try:

        conditions = [
            "calculated_sales IS NOT NULL"
        ]

        parameters = []

        # Month filter
        if month:

            conditions.append(
                "SUBSTR(transaction_date, 1, 7) = ?"
            )

            parameters.append(month)

        # Location filter
        if location:

            conditions.append(
                "TRIM(location) = ?"
            )

            parameters.append(location)

        # Payment method filter
        if payment_method:

            conditions.append(
                "TRIM(payment_method) = ?"
            )

            parameters.append(payment_method)

        where_clause = " AND ".join(conditions)

        # Filtered KPIs
        kpi = connection.execute(
            f"""
            SELECT
                COALESCE(SUM(calculated_sales), 0) AS total_sales,
                COUNT(*) AS valid_transactions,
                COALESCE(SUM(quantity), 0) AS total_quantity
            FROM sales
            WHERE {where_clause}
            """,
            parameters
        ).fetchone()

        total_sales = float(kpi["total_sales"])

        valid_transactions = int(
            kpi["valid_transactions"]
        )

        total_quantity = float(
            kpi["total_quantity"]
        )

        average_transaction = (
            total_sales / valid_transactions
            if valid_transactions > 0
            else 0
        )

        # Monthly revenue chart
        monthly_rows = connection.execute(
            f"""
            SELECT
                SUBSTR(transaction_date, 1, 7) AS month,
                SUM(calculated_sales) AS sales
            FROM sales
            WHERE {where_clause}
              AND transaction_date IS NOT NULL
              AND TRIM(transaction_date) != ''
            GROUP BY month
            ORDER BY month
            """,
            parameters
        ).fetchall()

        monthly_labels = [
            row["month"] for row in monthly_rows
        ]

        monthly_values = [
            round(float(row["sales"]), 2)
            for row in monthly_rows
        ]

        # Payment method chart
        payment_rows = connection.execute(
            f"""
            SELECT
                TRIM(payment_method) AS payment_method,
                SUM(calculated_sales) AS sales
            FROM sales
            WHERE {where_clause}
              AND payment_method IS NOT NULL
              AND TRIM(payment_method) != ''
            GROUP BY TRIM(payment_method)
            ORDER BY sales DESC
            """,
            parameters
        ).fetchall()

        payment_labels = [
            row["payment_method"]
            for row in payment_rows
        ]

        payment_values = [
            round(float(row["sales"]), 2)
            for row in payment_rows
        ]

        # Location chart
        location_rows = connection.execute(
            f"""
            SELECT
                TRIM(location) AS location,
                SUM(calculated_sales) AS sales
            FROM sales
            WHERE {where_clause}
              AND location IS NOT NULL
              AND TRIM(location) != ''
            GROUP BY TRIM(location)
            ORDER BY sales DESC
            """,
            parameters
        ).fetchall()

        location_labels = [
            row["location"]
            for row in location_rows
        ]

        location_values = [
            round(float(row["sales"]), 2)
            for row in location_rows
        ]

        return {
            "total_sales": round(total_sales, 2),
            "valid_transactions": valid_transactions,
            "total_quantity": total_quantity,
            "average_transaction": round(
                average_transaction, 2
            ),
            "monthly_labels": monthly_labels,
            "monthly_values": monthly_values,
            "payment_labels": payment_labels,
            "payment_values": payment_values,
            "location_labels": location_labels,
            "location_values": location_values
        }

    finally:
        connection.close()


# ==========================================
# 9. CANVAS ADVISOR - SALES INSIGHTS
# ==========================================

def get_canvas_advisor_sales_insights():

    connection = get_connection()

    try:

        # Overall sales KPIs
        kpi = connection.execute("""
            SELECT
                COALESCE(SUM(calculated_sales), 0) AS total_sales,
                COUNT(*) AS total_transactions
            FROM sales
            WHERE calculated_sales IS NOT NULL
        """).fetchone()

        total_sales = float(kpi["total_sales"])
        total_transactions = int(kpi["total_transactions"])

        average_transaction = (
            total_sales / total_transactions
            if total_transactions > 0
            else 0
        )

        # Monthly sales analysis
        monthly_rows = connection.execute("""
            SELECT
                SUBSTR(transaction_date, 1, 7) AS month,
                SUM(calculated_sales) AS sales
            FROM sales
            WHERE transaction_date IS NOT NULL
              AND TRIM(transaction_date) != ''
              AND calculated_sales IS NOT NULL
            GROUP BY SUBSTR(transaction_date, 1, 7)
            ORDER BY month
        """).fetchall()

        monthly_data = [
            {
                "month": row["month"],
                "sales": round(float(row["sales"]), 2)
            }
            for row in monthly_rows
        ]

        # Highest and lowest revenue months
        highest_month = (
            max(monthly_data, key=lambda x: x["sales"])
            if monthly_data else None
        )

        lowest_month = (
            min(monthly_data, key=lambda x: x["sales"])
            if monthly_data else None
        )

        # Latest month sales change
        sales_change = None
        sales_change_percentage = None

        if len(monthly_data) >= 2:

            previous_sales = monthly_data[-2]["sales"]
            latest_sales = monthly_data[-1]["sales"]

            sales_change = round(
                latest_sales - previous_sales, 2
            )

            if previous_sales != 0:

                sales_change_percentage = round(
                    (sales_change / previous_sales) * 100,
                    2
                )

        return {
            "total_sales": round(total_sales, 2),
            "total_transactions": total_transactions,
            "average_transaction": round(
                average_transaction, 2
            ),
            "monthly_data": monthly_data,
            "highest_month": highest_month,
            "lowest_month": lowest_month,
            "sales_change": sales_change,
            "sales_change_percentage": sales_change_percentage
        }

    finally:
        connection.close()
# ==========================================
# 10. CANVAS ADVISOR - MENU INSIGHTS
# ==========================================

def get_canvas_advisor_menu_insights():

    connection = get_connection()

    try:

        rows = connection.execute("""
            SELECT
                item,
                SUM(quantity) AS total_quantity,
                SUM(calculated_sales) AS total_revenue
            FROM sales
            WHERE item IS NOT NULL
              AND TRIM(item) != ''
              AND calculated_sales IS NOT NULL
              AND quantity IS NOT NULL
            GROUP BY item
            ORDER BY total_revenue DESC
        """).fetchall()

        menu_items = [
            {
                "item": row["item"],
                "quantity": int(row["total_quantity"]),
                "revenue": round(float(row["total_revenue"]), 2)
            }
            for row in rows
        ]

        best_item = menu_items[0] if menu_items else None
        lowest_item = menu_items[-1] if menu_items else None

        total_menu_revenue = round(
            sum(item["revenue"] for item in menu_items), 2
        )

        return {
            "menu_items": menu_items,
            "best_item": best_item,
            "lowest_item": lowest_item,
            "total_menu_revenue": total_menu_revenue,
            "total_items": len(menu_items)
        }

    finally:
        connection.close()
# ==========================================
# 9. TEST ANALYTICS
# ==========================================

if __name__ == "__main__":

    print("CafeCanvas Analytics Test")

    print("\nAvailable Filters:")
    print(get_filter_options())

    print("\nSales Studio Data:")
    print(get_sales_studio_data())
    print("\nCanvas Advisor Sales Insights:")
    print(get_canvas_advisor_sales_insights())
    print("\nCanvas Advisor Menu Insights:")
    print(get_canvas_advisor_menu_insights())

    print("\nAnalytics test completed.")
