
import os
import pandas as pd


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data", "cafecanvas_clean_sales.csv")
OUTPUT_PATH = os.path.join(BASE_DIR, "data", "forecast_ready_sales.csv")

COLUMN_NAMES = [
    "transaction_id",
    "item",
    "quantity",
    "price_per_unit",
    "total_spent",
    "payment_method",
    "location",
    "transaction_date",
    "validated_total",
    "is_valid",
    "valid_quantity",
    "valid_price"
]


def prepare_daily_sales():
    """Prepare daily sales data from the original CSV."""

    df = pd.read_csv(DATA_PATH, header=None, names=COLUMN_NAMES)

    if len(df.columns) != 12:
        raise ValueError("Expected 12 columns in the sales CSV.")

    df["transaction_date"] = pd.to_datetime(
        df["transaction_date"], errors="coerce"
    )
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
    df["total_spent"] = pd.to_numeric(df["total_spent"], errors="coerce")

    dated_df = df.dropna(subset=["transaction_date"]).copy()

    if dated_df.empty:
        raise ValueError("No valid transaction dates found.")

    dated_df["transaction_date"] = (
        dated_df["transaction_date"].dt.normalize()
    )

    daily_sales = (
        dated_df.groupby("transaction_date")
        .agg(
            daily_revenue=("total_spent", lambda x: x.sum(min_count=1)),
            daily_quantity=("quantity", lambda x: x.sum(min_count=1)),
            transaction_count=("transaction_id", "count")
        )
        .sort_index()
    )

    full_dates = pd.date_range(
        start=daily_sales.index.min(),
        end=daily_sales.index.max(),
        freq="D"
    )

    daily_sales = daily_sales.reindex(full_dates)
    daily_sales.index.name = "date"

    daily_sales["transaction_count"] = (
        daily_sales["transaction_count"].fillna(0).astype(int)
    )
    daily_sales["recorded_sales_day"] = (
        daily_sales["transaction_count"] > 0
    )

    daily_sales = daily_sales.reset_index()
    daily_sales.to_csv(OUTPUT_PATH, index=False)

    print("\n========== FORECAST DATA PREPARATION ==========")
    print("Original transactions:", len(df))
    print("Transactions with valid dates:", len(dated_df))
    print("Transactions with missing dates:",
          df["transaction_date"].isna().sum())
    print("Daily date range:", len(daily_sales), "days")
    print("Days with recorded transactions:",
          int(daily_sales["recorded_sales_day"].sum()))
    print("Days without recorded transactions:",
          int((daily_sales["transaction_count"] == 0).sum()))
    print("\nForecast-ready data saved:", OUTPUT_PATH)

    return daily_sales


def calculate_moving_average(values, window=7):
    """Calculate the average of the latest available observations."""

    if window < 1:
        raise ValueError("Window must be at least 1.")

    series = pd.to_numeric(pd.Series(values), errors="coerce").dropna()

    if len(series) < window:
        raise ValueError(
            f"At least {window} valid observations are required."
        )

    return float(series.tail(window).mean())


def get_forecast_baseline(window=7):
    """Calculate the daily revenue and quantity forecast baseline."""

    if not os.path.exists(OUTPUT_PATH):
        raise FileNotFoundError(
            "Forecast-ready data not found. Run prepare_daily_sales() first."
        )

    data = pd.read_csv(OUTPUT_PATH, parse_dates=["date"])
    data = data.sort_values("date")

    # Only use dates with recorded transactions.
    data = data[data["recorded_sales_day"] == True]

    average_revenue = calculate_moving_average(
        data["daily_revenue"], window
    )
    average_quantity = calculate_moving_average(
        data["daily_quantity"], window
    )

    result = {
        "method": f"{window}-day moving average",
        "window": window,
        "average_daily_revenue": round(average_revenue, 2),
        "average_daily_quantity": round(average_quantity, 2),
        "last_recorded_date": data["date"].max().strftime("%Y-%m-%d")
    }

    return result


if __name__ == "__main__":
    prepare_daily_sales()

    print("\n========== FORECAST BASELINE ==========")
    baseline = get_forecast_baseline(window=7)

    for key, value in baseline.items():
        print(f"{key}: {value}")
