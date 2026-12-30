
import pandas as pd
import matplotlib.pyplot as plt

# Load the monthly sales summary
df = pd.read_csv("monthly_sales.csv")

# Exclude the separate undated-sales row
df = df[df["Month"] != "Undated Sales"].copy()

# Convert month labels into readable dates
df["Month"] = pd.to_datetime(df["Month"], format="%Y-%m")
df = df.sort_values("Month")

# Create the monthly sales chart
plt.figure(figsize=(10, 5))
plt.plot(
    df["Month"],
    df["Calculated Sales"],
    marker="o"
)

plt.title("CafeCanvas - Monthly Sales Trend (2023)")
plt.xlabel("Month")
plt.ylabel("Sales")
plt.xticks(rotation=45)
plt.grid(True, alpha=0.3)
plt.tight_layout()

# Save the chart in your project folder
plt.savefig("monthly_sales_trend.png", dpi=150)
plt.show()
