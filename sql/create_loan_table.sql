CREATE TABLE IF NOT EXISTS loan (
    customer_id VARCHAR(20) PRIMARY KEY,
    age INTEGER,
    employment_type VARCHAR(40),
    annual_income DECIMAL(15,2),
    loan_amount DECIMAL(15,2),
    loan_tenure INTEGER,
    credit_score DECIMAL(6,2),
    existing_loans INTEGER,
    debt_to_income_ratio DECIMAL(10,3),
    missed_payments INTEGER,
    loan_purpose VARCHAR(40),
    default_status TINYINT,
    loan_to_income_ratio DECIMAL(10,3),
    credit_score_band VARCHAR(20),
    age_group VARCHAR(20)
);
