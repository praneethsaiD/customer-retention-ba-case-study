# Customer Loyalty and Retention Analysis

A portfolio business analysis case using UCI Online Retail II. The static dashboard is in index.html.

## Source
Chen, D. (2012). Online Retail II [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5CG6D

The source is licensed CC BY 4.0. The dashboard and summaries are derived from the source.

## Reproduce
Download and extract the [official workbook](https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip) into a folder named source, keeping the filename online_retail_II.xlsx.

Run:

```text
python -m pip install -r requirements.txt
python analyze.py --output results
```

Open results/dashboard.html. Run analysis.sql against results/retail.sqlite using a SQLite viewer. Choose a fresh output directory on subsequent runs.

## Scope
Gross sales exclude cancellations and nonpositive lines. Customer metrics exclude missing IDs. The source has no reward-point or redemption records. See business_case.md for definitions, findings and proposed acceptance tests.

This portfolio case was generated with AI assistance. Review and reproduce it before presenting it.
