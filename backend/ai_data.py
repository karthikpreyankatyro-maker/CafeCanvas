
import json

from analytics import (
    get_canvas_advisor_sales_insights,
    get_canvas_advisor_menu_insights
)

from customer_voice_analytics import get_customer_voice_analytics
from inventory_analytics import get_inventory_analytics


def get_cafe_data():

    """
    Collect existing CafeCanvas analytics
    and prepare them for the AI Assistant.
    """

    cafe_data = {
        "sales": get_canvas_advisor_sales_insights(),

        "menu": get_canvas_advisor_menu_insights(),

        "customer_voice": get_customer_voice_analytics(),

        "inventory": get_inventory_analytics(),

        "data_notes": {
            "customer_reviews": (
                "Customer reviews are external TripAdvisor demo data. "
                "They are not verified reviews of the same café."
            ),
            "inventory": (
                "Inventory figures are illustrative demo data, "
                "not actual café stock records."
            )
        }
    }

    return cafe_data


def get_ai_context():

    """
    Convert CafeCanvas analytics into readable JSON
    that can be supplied to Gemini.
    """

    cafe_data = get_cafe_data()

    return json.dumps(
        cafe_data,
        indent=2,
        ensure_ascii=False,
        default=lambda value: (
            value.item() if hasattr(value, "item") else str(value)
        )
    )


if __name__ == "__main__":

    print("Preparing CafeCanvas data for AI...")

    context = get_ai_context()

    print("\nSUCCESS! CafeCanvas data is ready for Gemini.")

    print("\nData preview:")
    print(context[:2000])

    print("\nTotal context characters:", len(context))
