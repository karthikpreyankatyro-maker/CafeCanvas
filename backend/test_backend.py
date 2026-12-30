
import sqlite3
import os

from data_processing import (
    get_sales_summary,
    get_monthly_sales
)

from analytics import (
    sales_by_item,
    sales_by_payment,
    sales_by_location,
    monthly_sales_trend,
    top_selling_item
)

from app import app


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATABASE_PATH = os.path.join(
    BASE_DIR, "database", "cafecanvas.db"
)


def test_database():

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("SELECT COUNT(*) FROM sales")
    count = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(DISTINCT transaction_id)
        FROM sales
    """)
    unique_count = cursor.fetchone()[0]

    cursor.execute("PRAGMA table_info(sales)")
    columns = cursor.fetchall()

    connection.close()

    assert count == 9999, "Incorrect database record count"
    assert unique_count == count, "Duplicate transaction IDs found"
    assert len(columns) == 12, "Incorrect number of columns"

    print("PASS: Database connection and records")


def test_data_processing():

    summary = get_sales_summary()
    monthly = get_monthly_sales()

    assert summary["total_transactions"] == 9999
    assert summary["valid_transactions"] == 9006
    assert summary["total_sales"] > 0
    assert summary["total_quantity"] > 0
    assert summary["average_transaction_value"] > 0

    assert len(monthly["monthly_sales"]) == 12
    assert monthly["undated_sales"] >= 0

    print("PASS: Data processing and KPI calculations")


def test_analytics():

    item_data = sales_by_item()
    payment_data = sales_by_payment()
    location_data = sales_by_location()
    monthly_data = monthly_sales_trend()
    top_item = top_selling_item()

    assert len(item_data) > 0
    assert len(payment_data) > 0
    assert len(location_data) > 0
    assert len(monthly_data) == 12
    assert top_item is not None

    assert top_item[0] == "Salad"

    print("PASS: Sales analytics functions")


def test_flask_routes():

    with app.test_client() as client:

        home_response = client.get("/")
        dashboard_response = client.get("/dashboard")

        assert home_response.status_code == 200
        assert dashboard_response.status_code == 200

    print("PASS: Flask home and dashboard routes")


def run_all_tests():

    print("\n========== CAFECANVAS BACKEND TESTING ==========\n")

    test_database()
    test_data_processing()
    test_analytics()
    test_flask_routes()

    print("\nALL BACKEND TESTS PASSED!")
    print("CafeCanvas backend verification successful!")


if __name__ == "__main__":
    run_all_tests()
