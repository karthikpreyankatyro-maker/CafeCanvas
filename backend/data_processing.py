
import pandas as pd
import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CSV_PATH = os.path.join(
    BASE_DIR, "data", "cafecanvas_clean_sales.csv"
)

DATABASE_PATH = os.path.join(
    BASE_DIR, "database", "cafecanvas.db"
)

COLUMNS = [
    "Transaction ID",
    "Item",
    "Quantity",
    "Price Per Unit",
    "Total Spent",
    "Payment Method",
    "Location",
    "Transaction Date",
    "Calculated Sales",
    "Sales Available",
    "Date Available",
    "Quantity Inferred"
]


def load_dataset():
    df = pd.read_csv(CSV_PATH, header=None)

    if len(df.columns) != len(COLUMNS):
        raise ValueError(
            f"Expected 12 columns, found {len(df.columns)}"
        )

    df.columns = COLUMNS

    return df


def import_dataset():

    df = load_dataset()

    # Check transaction IDs before importing
    if df["Transaction ID"].isna().any():
        raise ValueError("Some transaction IDs are missing.")

    if df["Transaction ID"].duplicated().any():
        raise ValueError(
            "Duplicate transaction IDs found. Import stopped."
        )

    # Convert missing pandas values into Python None
    df = df.astype(object).where(pd.notna(df), None)

    records = []

    for row in df.itertuples(index=False, name=None):
        values = []

        for value in row:
            if hasattr(value, "item"):
                value = value.item()

            if isinstance(value, bool):
                value = int(value)

            values.append(value)

        records.append(tuple(values))

    connection = sqlite3.connect(DATABASE_PATH)

    try:
        cursor = connection.cursor()

        cursor.executemany("""
            INSERT INTO sales (
                transaction_id,
                item,
                quantity,
                price_per_unit,
                total_spent,
                payment_method,
                location,
                transaction_date,
                calculated_sales,
                sales_available,
                date_available,
                quantity_inferred
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, records)

        connection.commit()

        cursor.execute("SELECT COUNT(*) FROM sales")
        database_count = cursor.fetchone()[0]

        print("\nDATA IMPORT SUCCESSFUL!")
        print("CSV records:", len(records))
        print("Database records:", database_count)

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()



def get_sales_summary():

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    # Total valid sales
    cursor.execute("""
        SELECT SUM(calculated_sales)
        FROM sales
        WHERE calculated_sales IS NOT NULL
    """)
    total_sales = cursor.fetchone()[0] or 0

    # Total available quantity
    cursor.execute("""
        SELECT SUM(quantity)
        FROM sales
        WHERE quantity IS NOT NULL
    """)
    total_quantity = cursor.fetchone()[0] or 0

    # Number of transactions with valid sales
    cursor.execute("""
        SELECT COUNT(*)
        FROM sales
        WHERE calculated_sales IS NOT NULL
    """)
    valid_transactions = cursor.fetchone()[0]

    # Average transaction value
    average_transaction_value = (
        total_sales / valid_transactions
        if valid_transactions > 0 else 0
    )

    # Total transaction records
    cursor.execute("SELECT COUNT(*) FROM sales")
    total_transactions = cursor.fetchone()[0]

    connection.close()

    return {
        "total_sales": round(total_sales, 2),
        "total_quantity": round(total_quantity, 2),
        "average_transaction_value": round(
            average_transaction_value, 2
        ),
        "valid_transactions": valid_transactions,
        "total_transactions": total_transactions
    }


def get_monthly_sales():

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            substr(transaction_date, 1, 7) AS month,
            SUM(calculated_sales) AS monthly_sales
        FROM sales
        WHERE transaction_date IS NOT NULL
          AND calculated_sales IS NOT NULL
          AND length(transaction_date) >= 7
        GROUP BY month
        ORDER BY month
    """)

    monthly_data = cursor.fetchall()

    # Keep sales without dates separate
    cursor.execute("""
        SELECT SUM(calculated_sales)
        FROM sales
        WHERE transaction_date IS NULL
          AND calculated_sales IS NOT NULL
    """)

    undated_sales = cursor.fetchone()[0] or 0

    connection.close()

    return {
        "monthly_sales": monthly_data,
        "undated_sales": round(undated_sales, 2)
    }


def display_summary():

    summary = get_sales_summary()
    monthly = get_monthly_sales()

    print("\n========== CAFECANVAS SALES SUMMARY ==========")

    print("Total Sales:", summary["total_sales"])
    print("Total Quantity Sold:", summary["total_quantity"])

    print(
        "Average Transaction Value:",
        summary["average_transaction_value"]
    )

    print("Valid Sales Transactions:", summary["valid_transactions"])
    print("Total Transaction Records:", summary["total_transactions"])

    print("\n========== MONTHLY SALES ==========")

    for month, amount in monthly["monthly_sales"]:
        print(month, ":", round(amount, 2))

    print("\nUndated Sales:", monthly["undated_sales"])


if __name__ == "__main__":
    display_summary()
