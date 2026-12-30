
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

payment_sales = (
    df.dropna(subset=["Payment Method"])
      .groupby("Payment Method")["Calculated Sales"]
      .sum()
      .sort_values(ascending=False)
)

plt.figure(figsize=(9, 5))
payment_sales.plot(kind="bar")

plt.title("CafeCanvas - Sales by Payment Method")
plt.xlabel("Payment Method")
plt.ylabel("Total Sales")
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig("sales_by_payment.png", dpi=150)
plt.show()

print(payment_sales.round(2))
print("Chart saved as sales_by_payment.png")
