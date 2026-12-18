"""Build a retail BA case from the official UCI Online Retail II workbook."""
import argparse
import calendar
import csv
import json
import sqlite3
from datetime import datetime
from html import escape
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument("--input", type=Path, default=ROOT / "source" / "online_retail_II.xlsx")
parser.add_argument("--output", type=Path, default=ROOT / "results")
args = parser.parse_args()
args.output.mkdir(parents=True, exist_ok=True)
db_path = args.output / "retail.sqlite"
if db_path.exists():
    raise SystemExit("Database already exists. Choose a new --output folder to preserve it.")
db = sqlite3.connect(db_path)
db.execute("""CREATE TABLE sales (
 invoice TEXT NOT NULL, stock_code TEXT, description TEXT, quantity INTEGER NOT NULL,
 invoice_date TEXT NOT NULL, unit_price REAL NOT NULL, customer_id TEXT, country TEXT,
 source_sheet TEXT NOT NULL)""")
counts = dict(raw_rows=0, cancellations=0, nonpositive_quantity=0, nonpositive_price=0,
              invalid=0, retained=0, missing_customer_id=0)
book = load_workbook(args.input, read_only=True, data_only=True)
batch = []
for sheet in book:
    rows = sheet.values
    header = next(rows)
    expected = ("Invoice","StockCode","Description","Quantity","InvoiceDate","Price","Customer ID","Country")
    if tuple(header) != expected:
        raise ValueError(f"Unexpected columns in {sheet.title}: {header}")
    for row in rows:
        counts["raw_rows"] += 1
        invoice, stock, desc, qty, stamp, price, customer, country = row
        if invoice is None or not isinstance(stamp, datetime) or qty is None or price is None:
            counts["invalid"] += 1
            continue
        invoice = str(invoice).strip()
        if invoice.upper().startswith("C"):
            counts["cancellations"] += 1
            continue
        if qty <= 0:
            counts["nonpositive_quantity"] += 1
            continue
        if price <= 0:
            counts["nonpositive_price"] += 1
            continue
        cid = str(int(customer)) if customer is not None else None
        counts["missing_customer_id"] += int(cid is None)
        counts["retained"] += 1
        batch.append((invoice, str(stock) if stock is not None else None, desc, int(qty),
                      stamp.isoformat(sep=" "), float(price), cid, country, sheet.title))
        if len(batch) >= 10000:
            db.executemany("INSERT INTO sales VALUES (?,?,?,?,?,?,?,?,?)", batch)
            batch.clear()
    if batch:
        db.executemany("INSERT INTO sales VALUES (?,?,?,?,?,?,?,?,?)", batch)
        batch.clear()
book.close()
db.executescript("""
CREATE INDEX sales_customer_invoice ON sales(customer_id,invoice);
CREATE INDEX sales_date ON sales(invoice_date);
CREATE VIEW customer_summary AS
WITH invoices AS (
 SELECT customer_id, invoice, MIN(date(invoice_date)) AS purchase_date,
        SUM(quantity*unit_price) AS value
 FROM sales WHERE customer_id IS NOT NULL GROUP BY customer_id,invoice
), customers AS (
 SELECT customer_id, COUNT(*) AS orders, MIN(purchase_date) AS first_purchase,
        MAX(purchase_date) AS last_purchase, SUM(value) AS spend
 FROM invoices GROUP BY customer_id
), scored AS (
 SELECT *, CAST(julianday((SELECT date(MAX(invoice_date),'+1 day') FROM sales))
                  -julianday(last_purchase) AS INTEGER) AS recency_days
 FROM customers
)
SELECT *, CASE WHEN recency_days <= 90 AND orders >= 5 THEN 'Frequent recent'
               WHEN recency_days <= 90 THEN 'Recent occasional'
               WHEN recency_days <= 180 THEN 'At risk'
               ELSE 'Inactive' END AS segment FROM scored;
""")
def query(sql):
    cur = db.execute(sql)
    return [x[0] for x in cur.description], cur.fetchall()
def export(name, sql):
    cols, rows = query(sql)
    with (args.output / (name + ".csv")).open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(cols)
        w.writerows(rows)
    return rows
segments = export("segments", """SELECT segment, COUNT(*) AS customers,
 ROUND(SUM(spend),2) AS gross_sales_gbp, ROUND(AVG(orders),2) AS avg_orders,
 ROUND(AVG(recency_days),1) AS avg_recency_days
 FROM customer_summary GROUP BY segment ORDER BY customers DESC""")
months = export("monthly_sales", """SELECT substr(invoice_date,1,7) AS month,
 COUNT(DISTINCT invoice) AS invoices, ROUND(SUM(quantity*unit_price),2) AS gross_sales_gbp
 FROM sales GROUP BY 1 ORDER BY 1""")
export("country_sales", """SELECT country, COUNT(DISTINCT invoice) AS invoices,
 ROUND(SUM(quantity*unit_price),2) AS gross_sales_gbp FROM sales
 GROUP BY country ORDER BY gross_sales_gbp DESC""")
customers, repeat = db.execute("SELECT COUNT(*), SUM(orders>=2) FROM customer_summary").fetchone()
gross, invoices, first, last = db.execute("""SELECT ROUND(SUM(quantity*unit_price),2),
 COUNT(DISTINCT invoice), MIN(date(invoice_date)), MAX(date(invoice_date)) FROM sales""").fetchone()
metrics = dict(counts=counts, identified_customers=customers, repeat_customers=repeat,
               repeat_rate_pct=round(100*repeat/customers,2), gross_sales_gbp=gross,
               distinct_invoices=invoices, first_date=first, last_date=last,
               segments=segments, months=months)
(args.output / "metrics.json").write_text(json.dumps(metrics,indent=2),encoding="utf-8")
integrity = db.execute("PRAGMA integrity_check").fetchone()[0]
assert integrity == "ok"
assert counts["raw_rows"] == sum(counts[k] for k in
    ["cancellations","nonpositive_quantity","nonpositive_price","invalid","retained"])
db.commit()
db.close()
max_sales = max(r[2] for r in months)
bars = "".join(f'<div class="row"><span>{m}</span><div class="bar" style="width:{v/max_sales*65:.1f}%"></div><b>£{v:,.0f}</b></div>'
               for m, _, v in months)
table = "".join(f"<tr><td>{escape(s)}</td><td>{n:,}</td><td>£{v:,.2f}</td><td>{o}</td><td>{r}</td></tr>"
                for s,n,v,o,r in segments)
html = f"""<!doctype html><html lang="en"><meta charset="utf-8"><title>Retail retention analysis</title>
<style>body{{font:16px system-ui;color:#17212b;max-width:960px;margin:35px auto;padding:0 20px}}
h1,h2{{color:#164e63}}.cards,.row{{display:flex;gap:12px;align-items:center}}.cards{{flex-wrap:wrap}}
.card{{background:#eaf3f5;padding:16px;border-radius:8px}}.row{{margin:8px 0;font-size:13px}}.bar{{background:#087e8b;height:15px}}
td,th{{border:1px solid #ccd5da;padding:8px}}table{{border-collapse:collapse}}</style>
<h1>Customer Loyalty and Retention Analysis</h1><p>UCI Online Retail II · {first} to {last} · Positive sales lines only</p>
<div class="cards"><div class="card">Identified customers<br><strong>{customers:,}</strong></div>
<div class="card">Repeat purchase rate<br><strong>{100*repeat/customers:.2f}%</strong></div>
<div class="card">Gross sales<br><strong>£{gross:,.0f}</strong></div></div>
<h2>Customer segments</h2><table><tr><th>Segment</th><th>Customers</th><th>Gross sales</th><th>Avg orders</th><th>Avg recency days</th></tr>{table}</table>
<h2>Monthly gross sales</h2>{bars}<p>First and last months may be partial. Returns and cancellations are excluded.
Customer segmentation uses identified customers only. Figures describe this historical sample.</p></html>"""
(args.output / "dashboard.html").write_text(html,encoding="utf-8")
print(json.dumps({k:v for k,v in metrics.items() if k not in ("months","segments")},indent=2))
print("Segments:",segments)
