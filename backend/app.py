
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    send_file,
    jsonify,
    session
)

import os
import sqlite3
import secrets
import pandas as pd

# ==========================================
# EXISTING ANALYTICS IMPORTS
# ==========================================

from analytics import (
    get_sales_studio_data,
    get_filter_options,
    get_canvas_advisor_sales_insights,
    get_canvas_advisor_menu_insights
)

from customer_voice_analytics import get_customer_voice_analytics
from inventory_analytics import get_inventory_analytics

from inventory_manager import (
    load_inventory,
    add_ingredient,
    update_stock,
    update_ingredient,
    delete_ingredient
)

from report_analytics import (
    get_all_reports,
    get_sales_pdf_data,
    get_menu_pdf_data,
    get_customer_pdf_data,
    get_inventory_pdf_data,
    get_overall_business_report
)

from report_generator import (
    generate_pdf_report,
    generate_menu_pdf_report,
    generate_customer_pdf_report,
    generate_inventory_pdf_report,
    generate_overall_business_pdf_report
)

# ==========================================
# DEMAND FORECASTING
# ==========================================

from forecast_analytics import generate_forecasts

# ==========================================
# CANVAS AI ASSISTANT
# ==========================================

from ai_assistant import ask_gemini


# ==========================================
# 1. MAIN PROJECT DIRECTORY
# ==========================================

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)


# ==========================================
# 2. FLASK CONFIGURATION
# ==========================================

app = Flask(
    __name__,
    template_folder=os.path.join(
        BASE_DIR,
        "frontend",
        "templates"
    ),
    static_folder=os.path.join(
        BASE_DIR,
        "frontend",
        "static"
    )
)

# Use a private secret key from backend/.env
# Set FLASK_SECRET_KEY in .env before deployment.

app.secret_key = os.getenv("FLASK_SECRET_KEY")

if not app.secret_key:
    app.secret_key = secrets.token_hex(32)
    print(
        "WARNING: Using a temporary Flask secret key. "
        "Set FLASK_SECRET_KEY in backend/.env for stable sessions."
    )


# ==========================================
# 3. DATABASE LOCATION
# ==========================================

DATABASE_PATH = os.path.join(
    BASE_DIR,
    "database",
    "cafecanvas.db"
)


# ==========================================
# 4. DATABASE CONNECTION
# ==========================================

def get_database_connection():

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    return connection


# ==========================================
# 5. AI CONVERSATION STORAGE
# ==========================================

# Conversations are stored in server memory.
# Each browser session receives its own random ID.
# The latest 10 question-and-answer pairs are retained.
# Memory is cleared when Flask restarts.

AI_CHAT_SESSIONS = {}


def get_ai_chat_id():

    chat_id = session.get("ai_chat_id")

    if not chat_id:

        chat_id = secrets.token_urlsafe(24)

        session["ai_chat_id"] = chat_id

    return chat_id


# ==========================================
# 6. HOME PAGE
# ==========================================

@app.route("/")
def home():

    return render_template("index.html")


# ==========================================
# 7. MAIN DASHBOARD
# ==========================================

@app.route("/dashboard")
def dashboard():

    connection = get_database_connection()

    try:

        kpi = connection.execute("""
            SELECT
                COALESCE(SUM(calculated_sales), 0) AS total_sales,
                COALESCE(SUM(quantity), 0) AS total_quantity,
                COUNT(*) AS total_transactions,
                COUNT(calculated_sales) AS valid_sales_transactions
            FROM sales
        """).fetchone()

        total_sales = float(kpi["total_sales"])
        total_quantity = float(kpi["total_quantity"])
        total_transactions = int(kpi["total_transactions"])

        valid_transactions = int(
            kpi["valid_sales_transactions"]
        )

        average_transaction = (
            total_sales / valid_transactions
            if valid_transactions > 0
            else 0
        )

        monthly_data = connection.execute("""
            SELECT
                strftime('%Y-%m', transaction_date) AS month,
                SUM(calculated_sales) AS sales
            FROM sales
            WHERE transaction_date IS NOT NULL
              AND calculated_sales IS NOT NULL
            GROUP BY month
            ORDER BY month
        """).fetchall()

        monthly_labels = [
            row["month"] for row in monthly_data
        ]

        monthly_values = [
            round(float(row["sales"]), 2)
            for row in monthly_data
        ]

        item_data = connection.execute("""
            SELECT
                item,
                SUM(calculated_sales) AS sales
            FROM sales
            WHERE item IS NOT NULL
              AND TRIM(item) != ''
              AND calculated_sales IS NOT NULL
            GROUP BY item
            ORDER BY sales DESC
            LIMIT 5
        """).fetchall()

        top_items = [
            {
                "name": row["item"],
                "sales": round(float(row["sales"]), 2)
            }
            for row in item_data
        ]

        payment_data = connection.execute("""
            SELECT
                payment_method,
                SUM(calculated_sales) AS sales
            FROM sales
            WHERE payment_method IS NOT NULL
              AND TRIM(payment_method) != ''
              AND calculated_sales IS NOT NULL
            GROUP BY payment_method
            ORDER BY sales DESC
        """).fetchall()

        payment_labels = [
            row["payment_method"]
            for row in payment_data
        ]

        payment_values = [
            round(float(row["sales"]), 2)
            for row in payment_data
        ]

        location_data = connection.execute("""
            SELECT
                location,
                SUM(calculated_sales) AS sales
            FROM sales
            WHERE location IS NOT NULL
              AND TRIM(location) != ''
              AND calculated_sales IS NOT NULL
            GROUP BY location
            ORDER BY sales DESC
        """).fetchall()

        location_labels = [
            row["location"]
            for row in location_data
        ]

        location_values = [
            round(float(row["sales"]), 2)
            for row in location_data
        ]

        return render_template(
            "dashboard.html",
            total_sales=total_sales,
            total_quantity=total_quantity,
            total_transactions=total_transactions,
            average_transaction=average_transaction,
            monthly_labels=monthly_labels,
            monthly_values=monthly_values,
            top_items=top_items,
            payment_labels=payment_labels,
            payment_values=payment_values,
            location_labels=location_labels,
            location_values=location_values
        )

    finally:
        connection.close()


# ==========================================
# 8. SALES STUDIO
# ==========================================

@app.route("/sales-studio")
def sales_studio():

    selected_month = request.args.get("month", "")
    selected_location = request.args.get("location", "")

    selected_payment = request.args.get(
        "payment_method", ""
    )

    filters = get_filter_options()

    if selected_month not in filters["months"]:
        selected_month = ""

    if selected_location not in filters["locations"]:
        selected_location = ""

    if selected_payment not in filters["payment_methods"]:
        selected_payment = ""

    data = get_sales_studio_data(
        month=selected_month or None,
        location=selected_location or None,
        payment_method=selected_payment or None
    )

    return render_template(
        "sales_studio.html",
        data=data,
        filters=filters,
        selected_month=selected_month,
        selected_location=selected_location,
        selected_payment=selected_payment
    )


# ==========================================
# 9. MENU INTELLIGENCE
# ==========================================

@app.route("/menu-intelligence")
def menu_intelligence():

    connection = get_database_connection()

    try:

        kpi = connection.execute("""
            SELECT
                COUNT(DISTINCT item) AS total_items,
                COALESCE(SUM(calculated_sales), 0) AS total_revenue,
                COALESCE(SUM(quantity), 0) AS total_quantity
            FROM sales
            WHERE item IS NOT NULL
              AND TRIM(item) != ''
              AND calculated_sales IS NOT NULL
        """).fetchone()

        total_items = int(kpi["total_items"])
        total_revenue = float(kpi["total_revenue"])
        total_quantity = float(kpi["total_quantity"])

        item_data = connection.execute("""
            SELECT
                TRIM(item) AS item,
                SUM(calculated_sales) AS revenue,
                SUM(quantity) AS quantity_sold
            FROM sales
            WHERE item IS NOT NULL
              AND TRIM(item) != ''
              AND calculated_sales IS NOT NULL
            GROUP BY TRIM(item)
            ORDER BY revenue DESC
        """).fetchall()

        menu_items = [
            {
                "item": row["item"],
                "revenue": round(float(row["revenue"] or 0), 2),
                "quantity": float(row["quantity_sold"] or 0)
            }
            for row in item_data
        ]

        best_item = menu_items[0] if menu_items else None

        low_items = sorted(
            menu_items,
            key=lambda x: x["revenue"]
        )[:5]

        item_labels = [
            item["item"] for item in menu_items
        ]

        item_revenues = [
            item["revenue"] for item in menu_items
        ]

        item_quantities = [
            item["quantity"] for item in menu_items
        ]

        return render_template(
            "menu_intelligence.html",
            total_items=total_items,
            total_revenue=total_revenue,
            total_quantity=total_quantity,
            best_item=best_item,
            menu_items=menu_items,
            low_items=low_items,
            item_labels=item_labels,
            item_revenues=item_revenues,
            item_quantities=item_quantities
        )

    finally:
        connection.close()


# ==========================================
# 10. CUSTOMER VOICE
# ==========================================

@app.route("/customer-voice")
def customer_voice():

    analytics = get_customer_voice_analytics()

    return render_template(
        "customer_voice.html",
        analytics=analytics
    )


# ==========================================
# 11. STOCKSENSE
# ==========================================

@app.route("/stocksense")
def stocksense():

    analytics = get_inventory_analytics()

    message = request.args.get("message")
    error = request.args.get("error")

    return render_template(
        "stocksense.html",
        analytics=analytics,
        message=message,
        error=error
    )


@app.route("/stocksense/add", methods=["POST"])
def stocksense_add():

    try:
        add_ingredient(
            ingredient=request.form["ingredient"],
            category=request.form["category"],
            current_stock=float(request.form["current_stock"]),
            unit=request.form["unit"],
            minimum_stock=float(request.form["minimum_stock"]),
            unit_cost=float(request.form["unit_cost"]),
            supplier=request.form["supplier"]
        )

        return redirect(
            url_for("stocksense", message="Ingredient added successfully!")
        )

    except (ValueError, KeyError) as e:
        return redirect(
            url_for("stocksense", error=str(e))
        )


@app.route("/stocksense/update", methods=["POST"])
def stocksense_update():

    try:
        update_stock(
            ingredient=request.form["ingredient"],
            new_stock=float(request.form["new_stock"])
        )

        return redirect(
            url_for("stocksense", message="Stock updated successfully!")
        )

    except (ValueError, KeyError) as e:
        return redirect(
            url_for("stocksense", error=str(e))
        )


@app.route("/stocksense/delete", methods=["POST"])
def stocksense_delete():

    try:
        delete_ingredient(
            ingredient=request.form["ingredient"]
        )

        return redirect(
            url_for("stocksense", message="Ingredient deleted successfully!")
        )

    except (ValueError, KeyError) as e:
        return redirect(
            url_for("stocksense", error=str(e))
        )


@app.route("/stocksense/edit", methods=["POST"])
def stocksense_edit():

    try:
        update_ingredient(
            ingredient=request.form["ingredient"],
            category=request.form["category"],
            minimum_stock=float(request.form["minimum_stock"]),
            unit_cost=float(request.form["unit_cost"]),
            supplier=request.form["supplier"]
        )

        return redirect(
            url_for(
                "stocksense",
                message="Ingredient details updated successfully!"
            )
        )

    except (ValueError, KeyError) as e:
        return redirect(
            url_for("stocksense", error=str(e))
        )


# ==========================================
# 12. CANVAS ADVISOR
# ==========================================

@app.route("/canvas-advisor")
def canvas_advisor():

    sales_insights = get_canvas_advisor_sales_insights()
    menu_insights = get_canvas_advisor_menu_insights()
    customer_insights = get_customer_voice_analytics()
    inventory_insights = get_inventory_analytics()

    return render_template(
        "canvas_advisor.html",
        sales_insights=sales_insights,
        menu_insights=menu_insights,
        customer_insights=customer_insights,
        inventory_insights=inventory_insights
    )


# ==========================================
# 13. SMART REPORTS
# ==========================================

@app.route("/smart-reports")
def smart_reports():

    reports = get_all_reports()

    return render_template(
        "smart_reports.html",
        reports=reports
    )


# ==========================================
# 14. SALES REPORT PDF
# ==========================================

@app.route("/generate-sales-report")
def generate_sales_report():

    report_data = get_sales_pdf_data()

    pdf_path = generate_pdf_report(
        "Sales Revenue Report",
        report_data
    )

    return send_file(
        pdf_path,
        as_attachment=True,
        download_name=os.path.basename(pdf_path)
    )


# ==========================================
# 15. MENU REPORT PDF
# ==========================================

@app.route("/generate-menu-report")
def generate_menu_report():

    menu_data = get_menu_pdf_data()

    pdf_path = generate_menu_pdf_report(menu_data)

    return send_file(
        pdf_path,
        as_attachment=True,
        download_name=os.path.basename(pdf_path)
    )


# ==========================================
# 16. CUSTOMER REPORT PDF
# ==========================================

@app.route("/generate-customer-report")
def generate_customer_report():

    customer_data = get_customer_pdf_data()

    pdf_path = generate_customer_pdf_report(customer_data)

    return send_file(
        pdf_path,
        as_attachment=True,
        download_name=os.path.basename(pdf_path)
    )


# ==========================================
# 17. INVENTORY REPORT PDF
# ==========================================

@app.route("/generate-inventory-report")
def generate_inventory_report():

    inventory_data = get_inventory_pdf_data()

    pdf_path = generate_inventory_pdf_report(inventory_data)

    return send_file(
        pdf_path,
        as_attachment=True,
        download_name=os.path.basename(pdf_path)
    )


# ==========================================
# 18. OVERALL BUSINESS REPORT PDF
# ==========================================

@app.route("/generate-overall-report")
def generate_overall_report():

    overall_data = get_overall_business_report()

    pdf_path = generate_overall_business_pdf_report(
        overall_data
    )

    return send_file(
        pdf_path,
        as_attachment=True,
        download_name=os.path.basename(pdf_path)
    )


# ==========================================
# 19. DEMAND FORECASTING
# ==========================================

@app.route("/demand-forecasting")
def demand_forecasting():

    # Generate future predictions
    forecast = generate_forecasts()

    # Load historical daily sales
    historical_path = os.path.join(
        BASE_DIR,
        "data",
        "forecast_ready_sales.csv"
    )

    historical_data = pd.read_csv(
        historical_path,
        parse_dates=["date"]
    )

    historical_data = historical_data.dropna(
        subset=["daily_revenue"]
    ).sort_values("date").tail(30)

    # Historical chart data
    historical_labels = [
        date.strftime("%Y-%m-%d")
        for date in historical_data["date"]
    ]

    historical_values = [
        round(float(value), 2)
        for value in historical_data["daily_revenue"]
    ]

    # Predicted chart data
    future_predictions = forecast["all_predictions"]

    future_labels = [
        item["date"]
        for item in future_predictions
    ]

    predicted_values = [
        item["predicted_revenue"]
        for item in future_predictions
    ]

    # Combine historical and future dates
    chart_labels = historical_labels + future_labels

    chart_historical_values = (
        historical_values + [None] * len(future_labels)
    )

    chart_predicted_values = (
        [None] * len(historical_labels) + predicted_values
    )

    return render_template(
        "demand_forecasting.html",
        forecast=forecast,
        chart_labels=chart_labels,
        historical_values=chart_historical_values,
        predicted_values=chart_predicted_values
    )


# ==========================================
# 20. CANVAS AI ASSISTANT PAGE
# ==========================================

@app.route("/ai-assistant")
def ai_assistant_page():

    return render_template("ai_assistant.html")


# ==========================================
# 21. CANVAS AI CHAT API
# ==========================================

@app.route("/api/ai-chat", methods=["POST"])
def ai_chat():

    data = request.get_json(silent=True) or {}

    question = data.get("question", "")

    if not isinstance(question, str) or not question.strip():

        return jsonify({
            "error": "Please enter a valid question."
        }), 400

    question = question.strip()

    if len(question) > 1000:

        return jsonify({
            "error": "Your question is too long. Please use fewer than 1000 characters."
        }), 400

    # Identify this browser's conversation
    chat_id = get_ai_chat_id()

    # Get previous messages for this conversation
    history = AI_CHAT_SESSIONS.get(chat_id, [])

    # Ask Gemini using previous conversation
    answer = ask_gemini(
        question,
        history
    )

    # Do not save failed API responses
    if answer.startswith("Gemini connection error:"):

        return jsonify({
            "answer": answer
        }), 502

    # Add the latest question and answer
    history.extend([
        {
            "role": "user",
            "content": question
        },
        {
            "role": "assistant",
            "content": answer
        }
    ])

    # Keep only the latest 10 question-and-answer pairs
    AI_CHAT_SESSIONS[chat_id] = history[-20:]

    return jsonify({
        "answer": answer
    })


# ==========================================
# 22. CLEAR CANVAS AI CONVERSATION
# ==========================================

@app.route("/api/ai-chat/clear", methods=["POST"])
def clear_ai_chat():

    chat_id = session.get("ai_chat_id")

    if chat_id:
        AI_CHAT_SESSIONS.pop(chat_id, None)

    return jsonify({
        "message": "Conversation cleared successfully."
    })


# ==========================================
# 23. RUN FLASK APPLICATION
# ==========================================

if __name__ == "__main__":

    app.run(debug=True)
