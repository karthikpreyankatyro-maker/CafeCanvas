
import sqlite3
import os

# Locate the main CafeCanvas project folder
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Set database location
DATABASE_PATH = os.path.join(
    BASE_DIR, "database", "cafecanvas.db"
)

# Create database and sales table
def create_database():

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sales (
            transaction_id TEXT PRIMARY KEY,
            item TEXT,
            quantity REAL,
            price_per_unit REAL,
            total_spent REAL,
            payment_method TEXT,
            location TEXT,
            transaction_date TEXT,
            calculated_sales REAL,
            sales_available INTEGER,
            date_available INTEGER,
            quantity_inferred INTEGER
        )
    """)

    connection.commit()
    connection.close()

    print("CafeCanvas database created successfully!")
    print("Sales table created successfully!")
    print("Database location:", DATABASE_PATH)


def verify_database():

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("PRAGMA table_info(sales)")
    columns = cursor.fetchall()

    print("\nSales table columns:")

    for column in columns:
        print(column[1])

    connection.close()

if __name__ == "__main__":
    create_database()
    verify_database()
