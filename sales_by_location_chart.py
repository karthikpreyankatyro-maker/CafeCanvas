
import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("cafecanvas_clean_sales.csv", header=None)

df.columns = [
    "Transaction ID", "Item", "Quantity", "Price Per Unit",
    "Total Spent", "Payment Method", "Location",
    "Transaction Date", "Calculated Sales", "Sales Available",
    "Date Available", "Quantity Inferred"
]

df["Calculated Sales"] = pd.to_numeric(
    df["Calculated Sales"], errors="coerce"
)

location_sales = (
    df.dropna(subset=["Location"])
      .groupby("Location")["Calculated Sales"]
      .sum()
      .sort_values(ascending=False)
)

plt.figure(figsize=(8, 5))
location_sales.plot(kind="bar")

plt.title("CafeCanvas - Sales by Location")
plt.xlabel("Location")
plt.ylabel("Total Sales")
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig("sales_by_location.png", dpi=150)
plt.show()

print(location_sales.round(2))
print("Chart saved as sales_by_location.png")

