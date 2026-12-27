# Banking Loan Default Analysis

An analysis of 2,500 loan records to find which borrowers are more likely to default, using Python, MySQL and Tableau.

## Problem statement

In this dataset, 422 of 2,500 customers (16.9%) defaulted, and their loans make up 17.2% of the total loan amount. This project asks:

> Which borrowers are more likely to default, and what should the bank change when approving and monitoring loans?

## Dataset

| Group | Columns |
|---|---|
| Borrower | `customer_id`, `age`, `employment_type`, `annual_income` |
| Loan | `loan_amount`, `loan_tenure`, `loan_purpose` |
| Credit behaviour | `credit_score`, `existing_loans`, `debt_to_income_ratio`, `missed_payments` |
| Target | `default_status` (1 = defaulted) |

## Tools and process

1. **Python (Pandas, Matplotlib, Seaborn):** data cleaning and exploratory analysis
2. **MySQL:** business questions using aggregations, subqueries, CTEs and window functions
3. **Tableau:** interactive dashboard

## Data preparation

| Column | Missing values | Treatment |
|---|---|---|
| `employment_type` | 20 | Filled with "Unknown" |
| `annual_income` | 22 | Median of the same employment type |
| `credit_score` | 25 | Median |
| `debt_to_income_ratio` | 18 | Median |

New columns: `credit_score_band`, `age_group` and `loan_to_income_ratio` (loan amount divided by annual income).

Credit score bands: Poor (680 or below), Average (681–730), Good (731–770), Very Good (771–790) and Excellent (above 790).

## Dashboard

![Banking loan default dashboard](dashboard.png)

## Key findings

| Metric | Value |
|---|---|
| Customers | 2,500 |
| Defaulters | 422 |
| Default rate | 16.9% |
| Total loan amount | 1,118,625,000 |
| Loan amount of defaulters | 192,565,000 (17.2%) |

### 1. Default rate falls as credit score improves

| Band | Poor | Average | Good | Very Good | Excellent |
|---|---|---|---|---|---|
| Default rate | 28% | 16% | 8% | 5% | 3% |

The Poor band alone accounts for 264 of the 422 defaults (63%).

### 2. Default rate jumps after the first missed payment

| Missed payments | 0 | 1 | 2 | 3 or more |
|---|---|---|---|---|
| Default rate | 13% | 33% | 42% | 48% |

The "3 or more" group has only 23 customers.

### 3. Default rate rises with existing loans

| Existing loans | 0 | 1 | 2 | 3 | 4 or more |
|---|---|---|---|---|---|
| Default rate | 11% | 15% | 21% | 34% | 42% |

### 4. Unemployed borrowers are the riskiest employment group

| Employment type | Unemployed | Contract | Self-Employed | Salaried | Government |
|---|---|---|---|---|---|
| Default rate | 46% | 22% | 18% | 14% | 11% |

Unemployed borrowers are a small group of about 104 customers.

### 5. Other factors

- **Loan purpose:** debt consolidation (22%) and business (21%) loans default most, and education loans least (12%).
- **Age and tenure:** neither shows a clear trend.

## Recommendations

- Review applications in the Poor credit band more carefully, since they account for most defaults.
- Check total debt closely for applicants who already have three or more loans.
- Contact borrowers after their first missed payment.
- Consider asking unemployed applicants for a co-applicant or guarantor.

## Limitations

- The analysis shows patterns, not causes.
- Some groups are very small. For example, only one customer has five missed payments.
- 85 missing values were filled with estimates.
- It is not confirmed whether `missed_payments` includes payments missed on the current loan. If it does, it can help monitor existing borrowers but should not be used to approve new ones.
