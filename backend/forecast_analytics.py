
import os
import pandas as pd

from forecasting import get_forecast_baseline


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PREDICTIONS_PATH = os.path.join(
    BASE_DIR, "data", "forecast_predictions.csv"
)


def generate_forecasts():
    """Generate 7-day and 30-day sales and quantity predictions."""

    baseline = get_forecast_baseline(window=7)

    last_date = pd.to_datetime(baseline["last_recorded_date"])

    daily_revenue = baseline["average_daily_revenue"]
    daily_quantity = baseline["average_daily_quantity"]

    # Generate the next 30 calendar days.
    future_dates = pd.date_range(
        start=last_date + pd.Timedelta(days=1),
        periods=30,
        freq="D"
    )

    predictions = pd.DataFrame({
        "date": future_dates,
        "predicted_revenue": [daily_revenue] * 30,
        "predicted_quantity": [daily_quantity] * 30
    })

    # Save all 30 days.
    predictions.to_csv(PREDICTIONS_PATH, index=False)

    # Calculate 7-day and 30-day summaries.
    seven_days = predictions.head(7)
    thirty_days = predictions.head(30)

    result = {
        "method": baseline["method"],
        "last_recorded_date": baseline["last_recorded_date"],
        "average_daily_revenue": daily_revenue,
        "average_daily_quantity": daily_quantity,

        "seven_day": {
            "start_date": seven_days.iloc[0]["date"].strftime("%Y-%m-%d"),
            "end_date": seven_days.iloc[-1]["date"].strftime("%Y-%m-%d"),
            "predicted_revenue": round(
                seven_days["predicted_revenue"].sum(), 2
            ),
            "predicted_quantity": round(
                seven_days["predicted_quantity"].sum(), 2
            ),
            "daily_predictions": seven_days.to_dict("records")
        },

        "thirty_day": {
            "start_date": thirty_days.iloc[0]["date"].strftime("%Y-%m-%d"),
            "end_date": thirty_days.iloc[-1]["date"].strftime("%Y-%m-%d"),
            "predicted_revenue": round(
                thirty_days["predicted_revenue"].sum(), 2
            ),
            "predicted_quantity": round(
                thirty_days["predicted_quantity"].sum(), 2
            ),
            "daily_predictions": thirty_days.to_dict("records")
        },

        "all_predictions": predictions.to_dict("records"),
        "prediction_file": PREDICTIONS_PATH
    }

    # Convert dates to strings for easy JSON/API use.
    for item in result["seven_day"]["daily_predictions"]:
        item["date"] = item["date"].strftime("%Y-%m-%d")

    for item in result["thirty_day"]["daily_predictions"]:
        item["date"] = item["date"].strftime("%Y-%m-%d")

    for item in result["all_predictions"]:
        item["date"] = item["date"].strftime("%Y-%m-%d")

    return result


if __name__ == "__main__":
    forecast = generate_forecasts()

    print("\n========== 7-DAY FORECAST ==========")
    print("Period:", forecast["seven_day"]["start_date"],
          "to", forecast["seven_day"]["end_date"])
    print("Predicted revenue: ₹",
          forecast["seven_day"]["predicted_revenue"])
    print("Predicted quantity:",
          forecast["seven_day"]["predicted_quantity"])

    print("\n========== 30-DAY FORECAST ==========")
    print("Period:", forecast["thirty_day"]["start_date"],
          "to", forecast["thirty_day"]["end_date"])
    print("Predicted revenue: ₹",
          forecast["thirty_day"]["predicted_revenue"])
    print("Predicted quantity:",
          forecast["thirty_day"]["predicted_quantity"])

    print("\nFirst 5 daily predictions:")
    for row in forecast["all_predictions"][:5]:
        print(row)

    print("\nPredictions saved to:", PREDICTIONS_PATH)
