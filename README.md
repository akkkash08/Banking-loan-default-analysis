# Banking Loan Default Analysis

## Problem statement

In this data, 422 of 2,500 customers defaulted, and their loans make up 17.2% of the total loan amount. This project answers three questions:

1. Which customers should the bank check more strictly before approving a loan?
2. What rules could it use to approve loans?
3. Which borrowers are more likely to default, and what actions bank should take?

## Data and method

The data covers each customer's age, employment, income, loan details, credit score, existing loans, debt-to-income ratio (DTI), missed payments and default status.

1. **Cleaned** the data in Pandas, filling missing values in four columns.
2. **Added** credit score bands, age groups and loan-to-income ratio (loan amount divided by annual income).
3. **Analysed** the data in Python and MySQL.
4. **Presented** the results in a Tableau dashboard.

![Loan default dashboard](dashboard.png)

## What the data shows

| Factor | Default rate |
|---|---|
| Credit score | Falls from 28% (Poor) to 3% (Excellent) |
| Missed payments | 13% with none, 33% with one |
| Existing loans | 11% with none, 42% with four or more |
| Employment | 46% for Unemployed, 11% for Government |
| Loan purpose | 22% for Debt Consolidation, 12% for Education |

## Question 1: Who should be checked more strictly?

| Customer group | Default rate | Customers (approx.) |
|---|---|---|
| Unemployed | 46% | 104 |
| 3 or more existing loans | 36% | 240 |
| 1 or more missed payments | 36% | 470 |
| Poor credit score (680 or below) | 28% | 940 |

The average is 16.9%. The Poor credit group matters most, because it holds 264 of the 422 defaults. These groups overlap, and a stricter check does not mean automatic rejection.

## Question 2: What rules could approve loans?

Count each applicant's red flags:

| Red flag | Rule |
|---|---|
| Credit score | 680 or below |
| Missed payments (before applying) | 1 or more |
| DTI | Above 0.40 |
| Loan-to-income ratio | Above 1 (not used for home loans) |

| Red flags | Decision |
|---|---|
| 0 | Approve |
| 1 | Manual review of income and debts |
| 2 or more | Decline, or approve only with a guarantor or smaller loan |

Unemployed applicants, and those with 3 or more existing loans, get at least a manual review.

This is a proposed policy. The DTI and loan-to-income limits are starting points that still need testing.

## Question 3:Which borrowers are more likely to default, and what actions bank should take?

| Warning sign | Action |
|---|---|
| First missed payment | Contact the customer within a few days and find out why |
| Two or more missed payments | Offer a longer tenure with a lower monthly instalment |
| Several loans or high DTI | Pause top-up loans; offer debt counselling, or consolidation if it lowers payments |
| Job or income loss | Offer reduced payments or a short payment break |
| Poor credit score, no missed payments | Send reminders and encourage auto-debit |

- Contact customers with the most missed payments first, then those with the largest loans.
- Explain that a longer tenure or payment break can increase the total interest.
- Test each action on a random half of similar customers, and compare default rates after a few months.

## Limitations

- The results show patterns, not causes.
- Some groups are very small. Only one customer has five missed payments.
- 85 missing values were filled with estimates.
- It is not confirmed whether missed payments include payments on the current loan. If they do, use them only to monitor existing borrowers.

## Reproducible workflow

Create a virtual environment and install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Run the cleaning pipeline and holdout model evaluation:

```bash
make data
```

This reads `banking_loan_default_analysis_data.csv`, writes `loan_cleaned.csv`, and writes `model_report.json`. The model uses a stratified 75/25 train-test split and a logistic-regression baseline.

Run the focused tests:

```bash
make test
```

The test suite validates the cleaned shape, missing values, duplicate IDs, invalid credit scores, and holdout metrics.

## SQL setup

Create the MySQL table before importing `loan_cleaned.csv`:

```bash
mysql -u <username> -p <database> < sql/create_loan_table.sql
```

Import `loan_cleaned.csv` using MySQL Workbench or the MySQL `LOAD DATA` command. The existing `analysis.sql` file contains exploratory questions for the resulting `loan` table.
