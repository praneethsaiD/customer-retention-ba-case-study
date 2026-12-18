# Business analysis brief

## Objective
Help a retail manager understand repeat purchasing and prioritize customers for further retention research. Use historical invoice data to describe purchasing patterns.

## Stakeholders and scope
The retail manager prioritizes actions, marketing designs outreach and analytics maintains the measures. Scope includes positive sales, customer segmentation and trend reporting. Campaign impact, points balances and redemption behavior are outside scope because the source does not provide them.

## Data preparation
Both workbook sheets contain 1,067,371 line items. Exclude cancellation invoices, then nonpositive quantities and prices. The resulting 1,041,670 positive sales lines include 236,121 without customer IDs. Retain these lines for gross sales reporting and exclude them from customer-level measures. An invoice can contain several line items.

## Measures
- Gross sales is quantity multiplied by unit price, summed over retained lines. It excludes returns and is not net revenue.
- Repeat purchase rate is the share of identified customers with at least two distinct retained invoices.
- Recency is days from the last retained purchase to the day after the latest retained sale.
- Frequent recent means recency at most 90 days and at least five invoices. Recent occasional means recency at most 90 days and fewer than five invoices. At risk means 91 to 180 days. Inactive means more than 180 days. These are analytical labels, not verified churn.

## Findings
The cleaned data contains 5,878 identified customers, of whom 4,255 made at least two purchases. The repeat rate is 72.39%. Gross sales across all retained lines are £20,972,594.57.

Frequent recent customers number 1,623 and account for £13,044,527.18 in identified gross sales. The inactive segment contains 2,401 customers under the chosen recency rule. Historical observation and missing IDs limit interpretation.

## Recommendations
1. Review the frequent recent segment for service and retention opportunities.
2. Investigate whether inactive customers are seasonal buyers before targeting them.
3. Test any outreach with a comparison group and track incremental repeat purchases.

## Requirements and user stories
| ID | User story | Acceptance criterion |
| --- | --- | --- |
| US1 | As a manager, I want monthly gross sales. | Totals use only retained positive sales lines. |
| US2 | As an analyst, I want repeat purchase rate. | Customers with two or more distinct invoices are divided by identified customers. |
| US3 | As a marketer, I want recency segments. | Each identified customer belongs to exactly one segment using the stated rules. |
| US4 | As a manager, I want country comparisons. | Country totals include retained lines with missing customer IDs. |
| US5 | As an analyst, I want traceable exclusions. | Retained and excluded row counts reconcile to the source row count. |

## Proposed UAT scenarios
| Test | Story | Expected result |
| --- | --- | --- |
| UAT1 | US1 | A line with quantity 2 and price 5 contributes £10. |
| UAT2 | US2 | Two lines on one invoice count as one purchase. |
| UAT3 | US3 | A customer with 5 invoices and recency 90 is frequent recent. |
| UAT4 | US4 | A positive line without a customer ID contributes to country sales. |
| UAT5 | US5 | A cancellation invoice is excluded and the exclusion count increases. |

These are proposed acceptance scenarios. Review them with stakeholders before implementation.
