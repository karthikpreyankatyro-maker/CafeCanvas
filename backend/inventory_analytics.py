
import pandas as pd
import os

# Project directory
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

INVENTORY_FILE = os.path.join(
    BASE_DIR, "data", "inventory_demo.csv"
)


def get_inventory_analytics():

    # Load inventory dataset
    df = pd.read_csv(INVENTORY_FILE)

    # Convert numeric columns
    numeric_columns = [
        "Current Stock",
        "Minimum Stock",
        "Unit Cost (INR)"
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    # Validate required data
    df = df.dropna(
        subset=[
            "Ingredient",
            "Category",
            "Current Stock",
            "Minimum Stock",
            "Unit Cost (INR)"
        ]
    )

    df = df[
        (df["Current Stock"] >= 0) &
        (df["Minimum Stock"] >= 0) &
        (df["Unit Cost (INR)"] >= 0)
    ].copy()

    # Calculate inventory value
    df["Stock Value (INR)"] = (
        df["Current Stock"] * df["Unit Cost (INR)"]
    )

    # Determine stock status
    def get_stock_status(row):

        if row["Current Stock"] == 0:
            return "Out of Stock"

        elif row["Current Stock"] <= row["Minimum Stock"]:
            return "Low Stock"

        else:
            return "Available"

    df["Stock Status"] = df.apply(
        get_stock_status, axis=1
    )

    # Overall KPIs
    total_ingredients = len(df)

    total_inventory_value = round(
        df["Stock Value (INR)"].sum(), 2
    )

    low_stock_count = int(
        (df["Stock Status"] == "Low Stock").sum()
    )

    out_of_stock_count = int(
        (df["Stock Status"] == "Out of Stock").sum()
    )

    available_count = int(
        (df["Stock Status"] == "Available").sum()
    )

    # Category-wise inventory value
    category_data = (
        df.groupby("Category")["Stock Value (INR)"]
        .sum()
        .sort_values(ascending=False)
    )

    # Stock status distribution
    status_counts = (
        df["Stock Status"]
        .value_counts()
        .reindex(
            ["Available", "Low Stock", "Out of Stock"],
            fill_value=0
        )
    )

    # Low stock and out-of-stock ingredients
    alert_items = df[
        df["Stock Status"].isin(
            ["Low Stock", "Out of Stock"]
        )
    ]

    # Prepare ingredient records
    inventory_items = df.to_dict(orient="records")

    low_stock_items = alert_items.to_dict(
        orient="records"
    )

    # Return analytics
    return {
        "total_ingredients": total_ingredients,
        "total_inventory_value": total_inventory_value,
        "low_stock_count": low_stock_count,
        "out_of_stock_count": out_of_stock_count,
        "available_count": available_count,

        "category_labels": category_data.index.tolist(),
        "category_values": category_data.round(2).tolist(),

        "status_labels": status_counts.index.tolist(),
        "status_values": status_counts.astype(int).tolist(),

        "inventory_items": inventory_items,
        "low_stock_items": low_stock_items
    }


if __name__ == "__main__":

    data = get_inventory_analytics()

    print("\nSTOCKSENSE - INVENTORY ANALYTICS")
    print("--------------------------------------")

    print("Total Ingredients:", data["total_ingredients"])

    print(
        "Total Inventory Value: ₹",
        f'{data["total_inventory_value"]:,.2f}'
    )

    print("Available Ingredients:", data["available_count"])
    print("Low Stock Ingredients:", data["low_stock_count"])
    print("Out of Stock Ingredients:", data["out_of_stock_count"])

    print("\nSTOCK STATUS DISTRIBUTION")

    for label, count in zip(
        data["status_labels"],
        data["status_values"]
    ):
        print(label, ":", count)

    print("\nCATEGORY-WISE INVENTORY VALUE")

    for category, value in zip(
        data["category_labels"],
        data["category_values"]
    ):
        print(category, ":", f"₹{value:,.2f}")

    print("\nLOW STOCK ALERTS")

    for item in data["low_stock_items"]:
        print(
            item["Ingredient"],
            "- Current:",
            item["Current Stock"],
            item["Unit"],
            "- Minimum:",
            item["Minimum Stock"],
            item["Unit"],
            "- Status:",
            item["Stock Status"]
        )

    print("\nInventory analytics completed successfully!")
