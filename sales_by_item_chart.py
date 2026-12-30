
import pandas as pd
import matplotlib.pyplot as plt

# Load the CSV without treating the first transaction as headers
df = pd.read_csv("cafecanvas_clean_sales.csv", header=None)

# Assign the 12 columns in the order shown in your terminal
df.columns = [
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

# Convert sales to numbers
df["Calculated Sales"] = pd.to_numeric(
    df["Calculated Sales"], errors="coerce"
)

# Remove missing item names and calculate sales by item
item_sales = (
    df.dropna(subset=["Item"])
      .groupby("Item")["Calculated Sales"]
      .sum()
      .sort_values(ascending=False)
)

# Create the chart
plt.figure(figsize=(10, 6))
item_sales.plot(kind="bar")

plt.title("CafeCanvas - Sales by Item")
plt.xlabel("Menu Item")
plt.ylabel("Total Sales")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()

plt.savefig("sales_by_item.png", dpi=150)
plt.show()

print("\nSales by item:")
print(item_sales.round(2))
print("\nChart saved as sales_by_item.png")
