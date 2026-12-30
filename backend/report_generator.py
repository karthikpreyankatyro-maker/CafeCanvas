import os
import html
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    KeepTogether
)
from reportlab.graphics.shapes import Drawing
from reportlab.graphics.charts.barcharts import VerticalBarChart


# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

REPORT_FOLDER = os.path.join(BASE_DIR, "generated_reports")


# ==========================================
# 2. COLOUR THEME
# ==========================================

BROWN = colors.HexColor("#75483f")
DARK_BROWN = colors.HexColor("#57352f")
ROSE = colors.HexColor("#ead5cf")
LIGHT_ROSE = colors.HexColor("#fbf3ef")
TEXT_BROWN = colors.HexColor("#805e55")


# ==========================================
# 3. HELPER FUNCTIONS
# ==========================================

def format_value(value):

    if isinstance(value, float):
        return f"{value:,.2f}"

    if isinstance(value, int):
        return f"{value:,}"

    return str(value)


def create_table(data, col_widths):

    table = Table(data, colWidths=col_widths, repeatRows=1)

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), ROSE),
        ("TEXTCOLOR", (0, 0), (-1, 0), DARK_BROWN),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, ROSE),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, LIGHT_ROSE]),
        ("PADDING", (0, 0), (-1, -1), 8),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE")
    ]))

    return table


# ==========================================
# 4. MONTHLY SALES CHART
# ==========================================

def create_monthly_sales_chart(monthly_data):

    labels = []
    values = []

    if isinstance(monthly_data, dict):

        labels = list(monthly_data.keys())
        values = list(monthly_data.values())

    elif isinstance(monthly_data, list):

        for item in monthly_data:

            if isinstance(item, dict):

                month = item.get("month")
                sales = item.get("sales")

                if month is not None and sales is not None:
                    labels.append(str(month))
                    values.append(float(sales))

    if not labels or not values:
        return None

    drawing = Drawing(480, 230)

    chart = VerticalBarChart()

    chart.x = 45
    chart.y = 40
    chart.height = 155
    chart.width = 410

    chart.data = [values]
    chart.categoryAxis.categoryNames = labels

    chart.categoryAxis.labels.fontSize = 7
    chart.categoryAxis.labels.angle = 30

    chart.valueAxis.labels.fontSize = 8
    chart.valueAxis.valueMin = 0

    maximum = max(values)

    if maximum > 0:
        chart.valueAxis.valueMax = maximum * 1.2
        chart.valueAxis.valueStep = max(1, maximum / 5)

    chart.bars[0].fillColor = BROWN

    chart.categoryAxis.strokeColor = ROSE
    chart.valueAxis.strokeColor = ROSE

    drawing.add(chart)

    return drawing


# ==========================================
# 5. GENERATE PDF REPORT
# ==========================================

def generate_pdf_report(report_title, report_data):

    os.makedirs(REPORT_FOLDER, exist_ok=True)

    safe_name = "".join(
        char.lower() if char.isalnum() else "_"
        for char in report_title
    ).strip("_")

    filename = (
        f"{safe_name}_{datetime.now():%Y%m%d_%H%M%S}.pdf"
    )

    file_path = os.path.join(REPORT_FOLDER, filename)

    document = SimpleDocTemplate(
        file_path,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "CafeTitle",
        parent=styles["Title"],
        textColor=BROWN,
        fontSize=23,
        alignment=1,
        spaceAfter=15
    )

    heading_style = ParagraphStyle(
        "CafeHeading",
        parent=styles["Heading2"],
        textColor=BROWN,
        fontSize=14,
        spaceBefore=15,
        spaceAfter=9
    )

    normal_style = ParagraphStyle(
        "CafeNormal",
        parent=styles["Normal"],
        textColor=DARK_BROWN,
        fontSize=9,
        leading=14
    )

    story = []

    # Report heading
    story.append(Paragraph("CafeCanvas", title_style))

    story.append(Paragraph(
        html.escape(report_title),
        heading_style
    ))

    story.append(Paragraph(
        f"Generated on: {datetime.now():%d %B %Y, %I:%M %p}",
        normal_style
    ))

    story.append(Spacer(1, 15))

    # ======================================
    # 6. MAIN KPI TABLE
    # ======================================

    table_data = [["Metric", "Value"]]

    for key, value in report_data.items():

        if isinstance(value, (dict, list)):
            continue

        table_data.append([
            key.replace("_", " ").title(),
            format_value(value)
        ])

    if len(table_data) > 1:

        story.append(Paragraph(
            "Key Performance Indicators",
            heading_style
        ))

        story.append(create_table(
            table_data,
            [75 * mm, 90 * mm]
        ))

        story.append(Spacer(1, 12))

    # ======================================
    # 7. MONTHLY SALES CHART
    # ======================================

    monthly_data = report_data.get("monthly_sales")

    if monthly_data:

        chart = create_monthly_sales_chart(monthly_data)

        if chart:

            story.append(Paragraph(
                "Monthly Sales Performance",
                heading_style
            ))

            story.append(chart)
            story.append(Spacer(1, 12))

    # ======================================
    # 8. OTHER DETAILED REPORT TABLES
    # ======================================

    for key, value in report_data.items():

        if not isinstance(value, (dict, list)):
            continue

        if key == "monthly_sales":
            continue

        section_title = key.replace("_", " ").title()

        story.append(Paragraph(
            html.escape(section_title),
            heading_style
        ))

        detail_data = []

        if isinstance(value, dict):

            detail_data.append(["Category", "Value"])

            for item, amount in value.items():

                detail_data.append([
                    str(item),
                    format_value(amount)
                ])

        elif isinstance(value, list):

            if value and isinstance(value[0], dict):

                headers = list(value[0].keys())

                detail_data.append([
                    str(header).replace("_", " ").title()
                    for header in headers
                ])

                for item in value:

                    detail_data.append([
                        format_value(item.get(header, ""))
                        for header in headers
                    ])

            elif value:

                detail_data.append(["Value"])

                for item in value:
                    detail_data.append([format_value(item)])

        if len(detail_data) > 1:

            column_count = len(detail_data[0])

            if column_count == 2:
                widths = [75 * mm, 90 * mm]
            else:
                widths = [165 * mm / column_count] * column_count

            story.append(create_table(detail_data, widths))
            story.append(Spacer(1, 12))

    # ======================================
    # 9. REPORT FOOTER
    # ======================================

    story.append(Spacer(1, 20))

    story.append(Paragraph(
        "<i>CafeCanvas - Your café, understood through data.</i>",
        normal_style
    ))

    document.build(story)

    return file_path


# ==========================================
# 10. TEST PDF GENERATION
# ==========================================

if __name__ == "__main__":

    sample_data = {

        "total_sales": 80494.50,
        "valid_transactions": 9006,
        "average_transaction": 8.94,

        "monthly_sales": [
            {"month": "2023-01", "sales": 6452.50},
            {"month": "2023-02", "sales": 6055.00},
            {"month": "2023-03", "sales": 6482.00},
            {"month": "2023-04", "sales": 6505.50},
            {"month": "2023-05", "sales": 6191.00},
            {"month": "2023-06", "sales": 6678.00},
            {"month": "2023-07", "sales": 6366.50},
            {"month": "2023-08", "sales": 6453.00},
            {"month": "2023-09", "sales": 6205.50},
            {"month": "2023-10", "sales": 6512.00},
            {"month": "2023-11", "sales": 6418.00},
            {"month": "2023-12", "sales": 6387.50}
        ],

        "payment_methods": {
            "Digital Wallet": 18530,
            "Cash": 18506,
            "Credit Card": 18437
        }

    }

    result = generate_pdf_report(
        "Sales Revenue Report",
        sample_data
    )

    print("\nCafeCanvas PDF Report")
    print("------------------------------")
    print("PDF generated successfully!")
    print("Saved at:", result)
# ==========================================
# GENERATE MENU PERFORMANCE PDF
# ==========================================

def generate_menu_pdf_report(menu_data):

    from reportlab.graphics.shapes import Drawing
    from reportlab.graphics.charts.barcharts import VerticalBarChart

    os.makedirs(REPORT_FOLDER, exist_ok=True)

    filename = f"menu_performance_report_{datetime.now():%Y%m%d_%H%M%S}.pdf"
    file_path = os.path.join(REPORT_FOLDER, filename)

    document = SimpleDocTemplate(
        file_path,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "MenuCafeTitle",
        parent=styles["Title"],
        fontSize=21,
        textColor=colors.HexColor("#75483f")
    )

    heading_style = ParagraphStyle(
        "MenuSectionHeading",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#985f53"),
        spaceBefore=15,
        spaceAfter=10
    )

    story = [
        Paragraph("CafeCanvas", title_style),
        Paragraph("Menu Performance Report", heading_style),
        Paragraph(
            f"Generated on: {datetime.now():%d %B %Y, %I:%M %p}",
            styles["Normal"]
        ),
        Spacer(1, 15),
        Paragraph("Menu Performance Summary", heading_style)
    ]

    summary = [
        ["Metric", "Value"],
        ["Total Menu Revenue", f'{menu_data["total_menu_revenue"]:,.2f}'],
        ["Total Menu Items", str(menu_data["total_items"])],
        ["Best Performing Item", menu_data["best_performing_item"]],
        ["Best Item Revenue", f'{menu_data["best_item_revenue"]:,.2f}'],
        ["Lowest Performing Item", menu_data["lowest_performing_item"]],
        ["Lowest Item Revenue", f'{menu_data["lowest_item_revenue"]:,.2f}']
    ]

    table = Table(summary, colWidths=[80 * mm, 85 * mm])

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#ead5cf")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#57352f")),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e5d2ca")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#fbf3ef")]),
        ("PADDING", (0, 0), (-1, -1), 8)
    ]))

    story.append(table)

    story.append(Paragraph("Item-wise Menu Performance", heading_style))

    item_table = [["Menu Item", "Quantity", "Revenue"]]

    for item in menu_data["menu_items"]:
        item_table.append([
            item["item"],
            f'{item["quantity"]:,}',
            f'{item["revenue"]:,.2f}'
        ])

    items = Table(
        item_table,
        colWidths=[65 * mm, 45 * mm, 55 * mm]
    )

    items.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#ead5cf")),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e5d2ca")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#fbf3ef")]),
        ("PADDING", (0, 0), (-1, -1), 8)
    ]))

    story.append(items)

    story.append(Paragraph("Revenue by Menu Item", heading_style))

    menu_items = menu_data["menu_items"]

    if menu_items:
        drawing = Drawing(460, 230)

        chart = VerticalBarChart()
        chart.x = 45
        chart.y = 55
        chart.width = 390
        chart.height = 145

        chart.data = [[item["revenue"] for item in menu_items]]
        chart.categoryAxis.categoryNames = [
            item["item"] for item in menu_items
        ]

        chart.categoryAxis.labels.angle = 35
        chart.categoryAxis.labels.boxAnchor = "ne"
        chart.categoryAxis.labels.fontSize = 7

        chart.valueAxis.valueMin = 0
        chart.bars[0].fillColor = colors.HexColor("#75483f")

        drawing.add(chart)
        story.append(drawing)

    story.append(Spacer(1, 15))

    story.append(Paragraph(
        "CafeCanvas - Your cafe, understood through data.",
        styles["Italic"]
    ))

    document.build(story)

    return file_path


def generate_customer_pdf_report(customer_data):

    story = []

    styles = getSampleStyleSheet()

    story.append(Paragraph(
        "Customer Voice Report",
        styles["Title"]
    ))

    story.append(Paragraph(
        f"Generated on: {datetime.now().strftime('%d-%m-%Y')}",
        styles["Normal"]
    ))

    story.append(Spacer(1, 20))

    # Customer KPIs
    story.append(Paragraph(
        "Customer Review Summary",
        styles["Heading2"]
    ))

    summary_data = [
        ["Metric", "Value"],
        ["Total Reviews", customer_data["total_reviews"]],
        ["Average Rating", f'{customer_data["average_rating"]} / 5']
    ]

    story.append(create_table(summary_data, [220, 220]))
    story.append(Spacer(1, 20))

    # Sentiment summary
    story.append(Paragraph(
        "Sentiment Analysis",
        styles["Heading2"]
    ))

    sentiment_data = [["Sentiment", "Count"]]

    for sentiment, count in customer_data["sentiment_summary"].items():
        sentiment_data.append([sentiment, count])

    story.append(create_table(sentiment_data, [220, 220]))
    story.append(Spacer(1, 15))

    # Sentiment percentages
    percentage_data = [["Sentiment", "Percentage"]]

    for sentiment, percentage in customer_data["sentiment_percentages"].items():
        percentage_data.append([sentiment, f"{percentage}%"])

    story.append(create_table(percentage_data, [220, 220]))
    story.append(Spacer(1, 20))

    # Rating distribution
    story.append(Paragraph(
        "Rating Distribution",
        styles["Heading2"]
    ))

    rating_data = [["Rating", "Number of Reviews"]]

    for rating, count in customer_data["rating_distribution"].items():
        rating_data.append([rating, count])

    story.append(create_table(rating_data, [220, 220]))
    story.append(Spacer(1, 20))

    # Monthly reviews
    story.append(Paragraph(
        "Monthly Review Trends",
        styles["Heading2"]
    ))

    monthly_data = [["Month", "Reviews"]]

    for month, count in customer_data["monthly_reviews"].items():
        monthly_data.append([month, count])

    story.append(create_table(monthly_data, [220, 220]))
    story.append(Spacer(1, 20))

    # Common positive words
    story.append(Paragraph(
        "Common Positive Words",
        styles["Heading2"]
    ))

    positive_data = [["Word", "Frequency"]]

    for word, count in customer_data["common_positive_words"].items():
        positive_data.append([word, count])

    story.append(create_table(positive_data, [220, 220]))
    story.append(Spacer(1, 15))

    # Common negative words
    story.append(Paragraph(
        "Common Negative Words",
        styles["Heading2"]
    ))

    negative_data = [["Word", "Frequency"]]

    for word, count in customer_data["common_negative_words"].items():
        negative_data.append([word, count])

    story.append(create_table(negative_data, [220, 220]))

    # Generate PDF
    filename = (
        f"customer_voice_report_"
        f"{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    )

    pdf_path = os.path.join(REPORT_FOLDER, filename)

    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=A4
    )

    doc.build(story)

    return pdf_path

# ==========================================
# INVENTORY PDF REPORT
# ==========================================

def generate_inventory_pdf_report(inventory_data):

    os.makedirs(REPORT_FOLDER, exist_ok=True)

    filename = f"inventory_report_{datetime.now():%Y%m%d_%H%M%S}.pdf"
    file_path = os.path.join(REPORT_FOLDER, filename)

    document = SimpleDocTemplate(
        file_path,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "InventoryCafeTitle",
        parent=styles["Title"],
        fontSize=21,
        textColor=colors.HexColor("#75483f")
    )

    heading_style = ParagraphStyle(
        "InventorySectionHeading",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#985f53"),
        spaceBefore=15,
        spaceAfter=10
    )

    story = [
        Paragraph("CafeCanvas", title_style),
        Paragraph("Inventory Management Report", heading_style),
        Paragraph(
            f"Generated on: {datetime.now():%d %B %Y, %I:%M %p}",
            styles["Normal"]
        ),
        Spacer(1, 15),
        Paragraph("Inventory Summary", heading_style)
    ]

    summary = [
        ["Metric", "Value"],
        ["Total Ingredients", str(inventory_data["total_ingredients"])],
        ["Total Inventory Value",
         f'₹{inventory_data["total_inventory_value"]:,.2f}'],
        ["Available Ingredients", str(inventory_data["available_count"])],
        ["Low Stock Ingredients", str(inventory_data["low_stock_count"])],
        ["Out of Stock Ingredients", str(inventory_data["out_of_stock_count"])]
    ]

    summary_table = Table(
        summary,
        colWidths=[80 * mm, 85 * mm]
    )

    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#ead5cf")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#57352f")),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e5d2ca")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#fbf3ef")]),
        ("PADDING", (0, 0), (-1, -1), 8)
    ]))

    story.append(summary_table)

    story.append(Paragraph("Stock Status Distribution", heading_style))

    status_table_data = [["Stock Status", "Number of Ingredients"]]

    for status, count in inventory_data["status_distribution"].items():
        status_table_data.append([status, str(count)])

    status_table = Table(
        status_table_data,
        colWidths=[80 * mm, 85 * mm]
    )

    status_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#ead5cf")),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e5d2ca")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#fbf3ef")]),
        ("PADDING", (0, 0), (-1, -1), 8)
    ]))

    story.append(status_table)

    story.append(Paragraph("Ingredient-wise Inventory Details", heading_style))

    item_table_data = [[
        "Ingredient",
        "Category",
        "Current Stock",
        "Minimum Stock",
        "Stock Value",
        "Status"
    ]]

    for item in inventory_data["inventory_items"]:
        item_table_data.append([
            str(item["Ingredient"]),
            str(item["Category"]),
            f'{item["Current Stock"]:g} {item["Unit"]}',
            f'{item["Minimum Stock"]:g} {item["Unit"]}',
            f'₹{item["Stock Value (INR)"]:,.2f}',
            str(item["Stock Status"])
        ])

    item_table = Table(
        item_table_data,
        colWidths=[36 * mm, 27 * mm, 28 * mm, 28 * mm, 30 * mm, 25 * mm],
        repeatRows=1
    )

    item_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#ead5cf")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#57352f")),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 7),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#e5d2ca")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#fbf3ef")]),
        ("PADDING", (0, 0), (-1, -1), 5)
    ]))

    story.append(item_table)

    story.append(Spacer(1, 15))

    story.append(Paragraph(
        "CafeCanvas - Your cafe, understood through data.",
        styles["Italic"]
    ))

    document.build(story)

    return file_path

# ==========================================
# OVERALL BUSINESS PDF REPORT
# ==========================================

def generate_overall_business_pdf_report(overall_data):

    os.makedirs(REPORT_FOLDER, exist_ok=True)

    filename = f"overall_business_report_{datetime.now():%Y%m%d_%H%M%S}.pdf"
    file_path = os.path.join(REPORT_FOLDER, filename)

    document = SimpleDocTemplate(
        file_path,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "OverallCafeTitle",
        parent=styles["Title"],
        fontSize=22,
        textColor=colors.HexColor("#75483f")
    )

    heading_style = ParagraphStyle(
        "OverallSectionHeading",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#985f53"),
        spaceBefore=16,
        spaceAfter=10
    )

    story = [
        Paragraph("CafeCanvas", title_style),
        Paragraph("Overall Business Performance Report", heading_style),
        Paragraph(
            f"Generated on: {datetime.now():%d %B %Y, %I:%M %p}",
            styles["Normal"]
        ),
        Spacer(1, 18)
    ]

    sales = overall_data["sales"]
    menu = overall_data["menu"]
    customer = overall_data["customer"]
    inventory = overall_data["inventory"]

    # BUSINESS OVERVIEW

    story.append(Paragraph("1. Business Overview", heading_style))

    overview = [
        ["Business Metric", "Value"],
        ["Total Sales", f'Rs. {sales["total_sales"]:,.2f}'],
        ["Valid Transactions", str(sales["total_transactions"])],
        ["Average Transaction Value", f'Rs. {sales["average_transaction"]:,.2f}'],
        ["Total Menu Revenue", f'Rs. {menu["total_menu_revenue"]:,.2f}'],
        ["Total Menu Items", str(menu["total_items"])],
        ["Customer Reviews", str(customer["total_reviews"])],
        ["Average Customer Rating", f'{customer["average_rating"]:.2f} / 5'],
        ["Total Ingredients", str(inventory["total_ingredients"])],
        ["Inventory Value", f'Rs. {inventory["total_inventory_value"]:,.2f}']
    ]

    overview_table = Table(overview, colWidths=[85 * mm, 80 * mm])

    overview_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#ead5cf")),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e5d2ca")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#fbf3ef")]),
        ("PADDING", (0, 0), (-1, -1), 7)
    ]))

    story.append(overview_table)

    # SALES PERFORMANCE

    story.append(Paragraph("2. Sales Performance", heading_style))

    sales_table_data = [["Month", "Sales Revenue"]]

    for entry in sales["monthly_data"]:
        sales_table_data.append([
            entry["month"],
            f'Rs. {entry["sales"]:,.2f}'
        ])

    sales_table = Table(
        sales_table_data,
        colWidths=[75 * mm, 90 * mm],
        repeatRows=1
    )

    sales_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#ead5cf")),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e5d2ca")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#fbf3ef")]),
        ("PADDING", (0, 0), (-1, -1), 6)
    ]))

    story.append(sales_table)

    # MENU PERFORMANCE

    story.append(Paragraph("3. Menu Performance", heading_style))

    story.append(Paragraph(
        f'Best Performing Item: {menu["best_item"]["item"]} '
        f'(Rs. {menu["best_item"]["revenue"]:,.2f})',
        styles["Normal"]
    ))

    story.append(Paragraph(
        f'Lowest Performing Item: {menu["lowest_item"]["item"]} '
        f'(Rs. {menu["lowest_item"]["revenue"]:,.2f})',
        styles["Normal"]
    ))

    menu_table_data = [["Menu Item", "Quantity", "Revenue"]]

    for item in menu["menu_items"]:
        menu_table_data.append([
            item["item"],
            f'{item["quantity"]:,}',
            f'Rs. {item["revenue"]:,.2f}'
        ])

    menu_table = Table(
        menu_table_data,
        colWidths=[65 * mm, 45 * mm, 55 * mm],
        repeatRows=1
    )

    menu_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#ead5cf")),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e5d2ca")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#fbf3ef")]),
        ("PADDING", (0, 0), (-1, -1), 6)
    ]))

    story.append(menu_table)

    # CUSTOMER VOICE

    story.append(Paragraph("4. Customer Voice", heading_style))

    customer_table_data = [
        ["Customer Metric", "Value"],
        ["Total Reviews", str(customer["total_reviews"])],
        ["Average Rating", f'{customer["average_rating"]:.2f} / 5'],
        ["Positive Reviews", str(customer["positive_count"])],
        ["Neutral Reviews", str(customer["neutral_count"])],
        ["Negative Reviews", str(customer["negative_count"])],
        ["Positive Sentiment", f'{customer["positive_percentage"]:.2f}%'],
        ["Neutral Sentiment", f'{customer["neutral_percentage"]:.2f}%'],
        ["Negative Sentiment", f'{customer["negative_percentage"]:.2f}%']
    ]

    customer_table = Table(
        customer_table_data,
        colWidths=[85 * mm, 80 * mm]
    )

    customer_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#ead5cf")),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e5d2ca")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#fbf3ef")]),
        ("PADDING", (0, 0), (-1, -1), 7)
    ]))

    story.append(customer_table)

    # INVENTORY PERFORMANCE

    story.append(Paragraph("5. Inventory Performance", heading_style))

    inventory_table_data = [
        ["Inventory Metric", "Value"],
        ["Total Ingredients", str(inventory["total_ingredients"])],
        ["Inventory Value", f'Rs. {inventory["total_inventory_value"]:,.2f}'],
        ["Available Ingredients", str(inventory["available_count"])],
        ["Low Stock Ingredients", str(inventory["low_stock_count"])],
        ["Out of Stock Ingredients", str(inventory["out_of_stock_count"])]
    ]

    inventory_table = Table(
        inventory_table_data,
        colWidths=[85 * mm, 80 * mm]
    )

    inventory_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#ead5cf")),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e5d2ca")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#fbf3ef")]),
        ("PADDING", (0, 0), (-1, -1), 7)
    ]))

    story.append(inventory_table)

    story.append(Spacer(1, 20))

    story.append(Paragraph(
        "CafeCanvas - Your cafe, understood through data.",
        styles["Italic"]
    ))

    document.build(story)

    return file_path
