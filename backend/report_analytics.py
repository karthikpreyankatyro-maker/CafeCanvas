
# ==========================================
# CAFECANVAS - SMART REPORT ANALYTICS
# ==========================================

from analytics import (
    get_canvas_advisor_sales_insights,
    get_canvas_advisor_menu_insights,
    get_sales_studio_data
)

from customer_voice_analytics import get_customer_voice_analytics
from inventory_analytics import get_inventory_analytics


# ==========================================
# 1. SALES & REVENUE REPORT
# ==========================================

def get_sales_report():

    return get_canvas_advisor_sales_insights()


# ==========================================
# 2. MENU PERFORMANCE REPORT
# ==========================================

def get_menu_report():

    return get_canvas_advisor_menu_insights()


# ==========================================
# 3. CUSTOMER VOICE REPORT
# ==========================================

def get_customer_report():

    return get_customer_voice_analytics()


# ==========================================
# 4. INVENTORY REPORT
# ==========================================

def get_inventory_report():

    return get_inventory_analytics()


# ==========================================
# 5. OVERALL BUSINESS REPORT
# ==========================================

def get_overall_business_report():

    sales = get_sales_report()
    menu = get_menu_report()
    customer = get_customer_report()
    inventory = get_inventory_report()

    return {
        "sales": sales,
        "menu": menu,
        "customer": customer,
        "inventory": inventory
    }


# ==========================================
# 6. GET ALL REPORTS
# ==========================================

def get_all_reports():

    return {
        "sales_report": get_sales_report(),
        "menu_report": get_menu_report(),
        "customer_report": get_customer_report(),
        "inventory_report": get_inventory_report(),
        "overall_report": get_overall_business_report()
    }


# ==========================================
# 7. TEST SMART REPORT ANALYTICS
# ==========================================

if __name__ == "__main__":

    print("\nCAFECANVAS SMART REPORTS")
    print("=" * 40)

    reports = get_all_reports()

    print("\n1. SALES REPORT")
    print("Total Revenue:",
          reports["sales_report"]["total_sales"])

    print("\n2. MENU REPORT")
    print("Total Menu Revenue:",
          reports["menu_report"]["total_menu_revenue"])

    print("\n3. CUSTOMER VOICE REPORT")
    print("Total Reviews:",
          reports["customer_report"]["total_reviews"])

    print("\n4. INVENTORY REPORT")
    print("Total Ingredients:",
          reports["inventory_report"]["total_ingredients"])

    print("\n5. OVERALL BUSINESS REPORT")
    print("Total Sales:",
          reports["overall_report"]["sales"]["total_sales"])

    print("\nSmart Reports analytics test completed!")
# ==========================================
# 8. PREPARE SALES DATA FOR PDF
# ==========================================

def get_sales_pdf_data():

    sales = get_sales_report()
    studio = get_sales_studio_data()

    monthly_sales = [
        {
            "month": month,
            "sales": amount
        }
        for month, amount in zip(
            studio["monthly_labels"],
            studio["monthly_values"]
        )
    ]

    payment_methods = dict(zip(
        studio["payment_labels"],
        studio["payment_values"]
    ))

    return {
        "total_sales": sales["total_sales"],
        "valid_transactions": sales["total_transactions"],
        "average_transaction": sales["average_transaction"],
        "monthly_sales": monthly_sales,
        "payment_methods": payment_methods
    }
# ==========================================
# 9. PREPARE MENU DATA FOR PDF
# ==========================================

def get_menu_pdf_data():

    menu = get_menu_report()

    menu_items = menu["menu_items"]

    return {
        "total_menu_revenue": menu["total_menu_revenue"],
        "total_items": menu["total_items"],

        "best_performing_item": menu["best_item"]["item"],
        "best_item_revenue": menu["best_item"]["revenue"],

        "lowest_performing_item": menu["lowest_item"]["item"],
        "lowest_item_revenue": menu["lowest_item"]["revenue"],

        "menu_items": menu_items
    }
# ====

# ==========================================
# 10. PREPARE CUSTOMER VOICE DATA FOR PDF
# ==========================================

def get_customer_pdf_data():

    customer = get_customer_report()

    sentiment_summary = {
        "Positive": customer["positive_count"],
        "Neutral": customer["neutral_count"],
        "Negative": customer["negative_count"]
    }

    sentiment_percentages = {
        "Positive (%)": customer["positive_percentage"],
        "Neutral (%)": customer["neutral_percentage"],
        "Negative (%)": customer["negative_percentage"]
    }

    rating_distribution = dict(zip(
        customer["rating_labels"],
        customer["rating_values"]
    ))

    monthly_reviews = dict(zip(
        customer["monthly_labels"],
        customer["monthly_values"]
    ))

    positive_words = dict(customer["positive_words"])
    negative_words = dict(customer["negative_words"])

    return {
        "total_reviews": customer["total_reviews"],
        "average_rating": customer["average_rating"],
        "sentiment_summary": sentiment_summary,
        "sentiment_percentages": sentiment_percentages,
        "rating_distribution": rating_distribution,
        "monthly_reviews": monthly_reviews,
        "common_positive_words": positive_words,
        "common_negative_words": negative_words
    }

# ==========================================
# INVENTORY PDF DATA
# ==========================================

def get_inventory_pdf_data():

    inventory = get_inventory_analytics()

    status_distribution = dict(zip(
        inventory["status_labels"],
        inventory["status_values"]
    ))

    return {
        "total_ingredients": inventory["total_ingredients"],
        "total_inventory_value": inventory["total_inventory_value"],
        "low_stock_count": inventory["low_stock_count"],
        "out_of_stock_count": inventory["out_of_stock_count"],
        "available_count": inventory["available_count"],
        "status_distribution": status_distribution,
        "inventory_items": inventory["inventory_items"],
        "low_stock_items": inventory["low_stock_items"]
    }
