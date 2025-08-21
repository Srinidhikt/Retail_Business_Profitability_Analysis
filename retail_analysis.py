import pandas as pd
import sqlite3
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
import os

# ------------------ File Paths ------------------
BASE_DIR = r"C:\Users\srini_5huvkqm\OneDrive\Desktop\RBP_PA"
DATA_FILE = os.path.join(BASE_DIR, "online_sales.csv")
DB_FILE = os.path.join(BASE_DIR, "retail.db")
PDF_FILE = os.path.join(BASE_DIR, "retail_report.pdf")

# ------------------ Load & Clean ------------------
def load_and_clean():
    print("Loading & cleaning data...")
    df = pd.read_csv(DATA_FILE)

    # normalize column names
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

    # rename problematic column if needed
    if "sub-category" in df.columns:
        df.rename(columns={"sub-category": "sub_category"}, inplace=True)

    print("Available columns after cleaning:", df.columns.tolist())
    return df

# ------------------ Save to SQLite ------------------
def save_to_sqlite(df):
    print("Saving cleaned data to SQLite DB...")
    conn = sqlite3.connect(DB_FILE)
    df.to_sql("sales_cleaned", conn, if_exists="replace", index=False)
    conn.close()

# ------------------ Run SQL Queries ------------------
def run_queries(db_file):
    print("Running SQL queries...")
    conn = sqlite3.connect(db_file)

    queries = {
        "sales_by_category": """
            SELECT category, sub_category,
                   SUM(sales) AS total_sales,
                   SUM(profit) AS total_profit,
                   ROUND(AVG(profit*100.0/sales), 2) AS avg_margin
            FROM sales_cleaned
            GROUP BY category, sub_category
            ORDER BY total_sales DESC;
        """,
        "top_customers": """
            SELECT customer_name,
                   SUM(sales) AS total_sales,
                   SUM(profit) AS total_profit
            FROM sales_cleaned
            GROUP BY customer_name
            ORDER BY total_sales DESC
            LIMIT 10;
        """,
        "regional_sales": """
            SELECT region,
                   SUM(sales) AS total_sales,
                   SUM(profit) AS total_profit
            FROM sales_cleaned
            GROUP BY region
            ORDER BY total_sales DESC;
        """
    }

    results = {}
    for name, q in queries.items():
        results[name] = pd.read_sql_query(q, conn)

    conn.close()
    return results

# ------------------ Generate PDF Report ------------------
def generate_pdf(results):
    print("Generating PDF report...")
    doc = SimpleDocTemplate(PDF_FILE, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []

    # Title
    story.append(Paragraph("Retail Business Performance Report", styles["Title"]))
    story.append(Spacer(1, 20))

    # Section: Sales by Category
    story.append(Paragraph("1. Sales by Category & Sub-Category", styles["Heading2"]))
    for _, row in results["sales_by_category"].iterrows():
        text = f"• {row['category']} → {row['sub_category']} | Sales: {row['total_sales']:.2f}, Profit: {row['total_profit']:.2f}, Margin: {row['avg_margin']}%"
        story.append(Paragraph(text, styles["Normal"]))
    story.append(Spacer(1, 15))

    # Section: Top Customers
    story.append(Paragraph("2. Top Customers by Sales", styles["Heading2"]))
    for _, row in results["top_customers"].iterrows():
        text = f"• {row['customer_name']} | Sales: {row['total_sales']:.2f}, Profit: {row['total_profit']:.2f}"
        story.append(Paragraph(text, styles["Normal"]))
    story.append(Spacer(1, 15))

    # Section: Regional Sales
    story.append(Paragraph("3. Regional Sales Performance", styles["Heading2"]))
    for _, row in results["regional_sales"].iterrows():
        text = f"• {row['region']} | Sales: {row['total_sales']:.2f}, Profit: {row['total_profit']:.2f}"
        story.append(Paragraph(text, styles["Normal"]))
    story.append(Spacer(1, 15))

    # Build PDF
    doc.build(story)
    print(f"✅ PDF saved as {PDF_FILE}")

# ------------------ Main ------------------
def main():
    df = load_and_clean()
    save_to_sqlite(df)
    results = run_queries(DB_FILE)
    generate_pdf(results)

if __name__ == "__main__":
    main()
