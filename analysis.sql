-- Run against results/retail.sqlite.
-- Sales contains positive, non-cancelled line items. Values are gross sales in GBP.

-- Monthly sales and invoice count
SELECT substr(invoice_date,1,7) AS month,
       COUNT(DISTINCT invoice) AS invoices,
       ROUND(SUM(quantity*unit_price),2) AS gross_sales_gbp
FROM sales GROUP BY 1 ORDER BY 1;

-- Repeat purchasing among customers with an ID
SELECT COUNT(*) AS identified_customers,
       SUM(orders>=2) AS repeat_customers,
       ROUND(100.0*SUM(orders>=2)/COUNT(*),2) AS repeat_pct
FROM customer_summary;

-- Segment comparison
SELECT segment, COUNT(*) AS customers, ROUND(SUM(spend),2) AS gross_sales_gbp,
       ROUND(AVG(orders),2) AS avg_orders, ROUND(AVG(recency_days),1) AS avg_recency_days
FROM customer_summary GROUP BY segment ORDER BY customers DESC;

-- Country performance, including rows without a customer ID
SELECT country, COUNT(DISTINCT invoice) AS invoices,
       ROUND(SUM(quantity*unit_price),2) AS gross_sales_gbp
FROM sales GROUP BY country ORDER BY gross_sales_gbp DESC;
