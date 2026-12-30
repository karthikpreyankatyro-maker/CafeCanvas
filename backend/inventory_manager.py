
import pandas as pd
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

INVENTORY_FILE = os.path.join(
    BASE_DIR, "data", "inventory_demo.csv"
)

COLUMNS = [
    "Ingredient",
    "Category",
    "Current Stock",
    "Unit",
    "Minimum Stock",
    "Unit Cost (INR)",
    "Supplier",
    "Last Restocked"
]


def load_inventory():

    if not os.path.exists(INVENTORY_FILE):
        raise FileNotFoundError("Inventory CSV file not found.")

    df = pd.read_csv(INVENTORY_FILE)

    for column in [
        "Current Stock",
        "Minimum Stock",
        "Unit Cost (INR)"
    ]:
        df[column] = pd.to_numeric(df[column], errors="raise")

    return df


def save_inventory(df):

    df.to_csv(INVENTORY_FILE, index=False)


def add_ingredient(
    ingredient,
    category,
    current_stock,
    unit,
    minimum_stock,
    unit_cost,
    supplier
):

    df = load_inventory()

    ingredient = ingredient.strip()

    if not ingredient:
        raise ValueError("Ingredient name cannot be empty.")

    if ingredient.casefold() in df["Ingredient"].str.casefold().values:
        raise ValueError("Ingredient already exists.")

    if current_stock < 0 or minimum_stock < 0 or unit_cost < 0:
        raise ValueError("Stock, minimum stock and cost cannot be negative.")

    if minimum_stock < 0:
        raise ValueError("Minimum stock cannot be negative.")

    new_item = {
        "Ingredient": ingredient,
        "Category": category.strip(),
        "Current Stock": current_stock,
        "Unit": unit.strip(),
        "Minimum Stock": minimum_stock,
        "Unit Cost (INR)": unit_cost,
        "Supplier": supplier.strip(),
        "Last Restocked": pd.Timestamp.today().strftime("%Y-%m-%d")
    }

    df = pd.concat(
        [df, pd.DataFrame([new_item])],
        ignore_index=True
    )

    save_inventory(df)

    return "Ingredient added successfully."


def update_stock(ingredient, new_stock):

    df = load_inventory()

    if new_stock < 0:
        raise ValueError("Stock cannot be negative.")

    matches = df["Ingredient"].str.casefold() == ingredient.strip().casefold()

    if not matches.any():
        raise ValueError("Ingredient not found.")

    df.loc[matches, "Current Stock"] = new_stock

    df.loc[matches, "Last Restocked"] = (
        pd.Timestamp.today().strftime("%Y-%m-%d")
    )

    save_inventory(df)

    return "Stock updated successfully."


def update_ingredient(
    ingredient,
    category=None,
    minimum_stock=None,
    unit_cost=None,
    supplier=None
):

    df = load_inventory()

    matches = df["Ingredient"].str.casefold() == ingredient.strip().casefold()

    if not matches.any():
        raise ValueError("Ingredient not found.")

    if minimum_stock is not None:
        if minimum_stock < 0:
            raise ValueError("Minimum stock cannot be negative.")
        df.loc[matches, "Minimum Stock"] = minimum_stock

    if unit_cost is not None:
        if unit_cost < 0:
            raise ValueError("Unit cost cannot be negative.")
        df.loc[matches, "Unit Cost (INR)"] = unit_cost

    if category is not None:
        df.loc[matches, "Category"] = category.strip()

    if supplier is not None:
        df.loc[matches, "Supplier"] = supplier.strip()

    save_inventory(df)

    return "Ingredient details updated successfully."


def delete_ingredient(ingredient):

    df = load_inventory()

    matches = df["Ingredient"].str.casefold() == ingredient.strip().casefold()

    if not matches.any():
        raise ValueError("Ingredient not found.")

    df = df.loc[~matches].copy()

    save_inventory(df)

    return "Ingredient deleted successfully."


def get_stock_value():

    df = load_inventory()

    df["Stock Value (INR)"] = (
        df["Current Stock"] * df["Unit Cost (INR)"]
    )

    return round(df["Stock Value (INR)"].sum(), 2)


if __name__ == "__main__":

    inventory = load_inventory()

    print("\nSTOCKSENSE - INVENTORY MANAGER")
    print("--------------------------------")

    print("Total ingredients:", len(inventory))
    print("Current inventory value: ₹", f"{get_stock_value():,.2f}")

    print("\nInventory manager is ready.")
    print("No inventory records were changed.")
