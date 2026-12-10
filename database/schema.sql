CREATE TABLE IF NOT EXISTS customers (
    customer_id BIGINT PRIMARY KEY,
    customer_type VARCHAR(30) NOT NULL,
    industry VARCHAR(100) NOT NULL,
    region VARCHAR(50) NOT NULL,
    annual_income NUMERIC(16, 2) NOT NULL
        CHECK (annual_income >= 0),
    credit_score INTEGER NOT NULL
        CHECK (credit_score BETWEEN 300 AND 850)
);

CREATE TABLE IF NOT EXISTS loans (
    loan_id BIGINT PRIMARY KEY,
    customer_id BIGINT NOT NULL,
    loan_type VARCHAR(50) NOT NULL,
    origination_date DATE NOT NULL,
    maturity_date DATE NOT NULL,
    principal_amount NUMERIC(16, 2) NOT NULL
        CHECK (principal_amount > 0),
    outstanding_balance NUMERIC(16, 2) NOT NULL
        CHECK (outstanding_balance >= 0),
    interest_rate NUMERIC(6, 2) NOT NULL
        CHECK (interest_rate >= 0),
    days_past_due INTEGER NOT NULL
        CHECK (days_past_due >= 0),
    collateral_value NUMERIC(16, 2) NOT NULL
        CHECK (collateral_value >= 0),
    probability_of_default NUMERIC(6, 4) NOT NULL
        CHECK (probability_of_default BETWEEN 0 AND 1),
    loss_given_default NUMERIC(6, 4) NOT NULL
        CHECK (loss_given_default BETWEEN 0 AND 1),
    default_flag SMALLINT NOT NULL
        CHECK (default_flag IN (0, 1)),

    CONSTRAINT fk_loan_customer
        FOREIGN KEY (customer_id)
        REFERENCES customers(customer_id)
);

CREATE INDEX IF NOT EXISTS idx_loans_customer_id
    ON loans(customer_id);

CREATE INDEX IF NOT EXISTS idx_loans_loan_type
    ON loans(loan_type);

CREATE INDEX IF NOT EXISTS idx_loans_default_flag
    ON loans(default_flag);

CREATE INDEX IF NOT EXISTS idx_loans_days_past_due
    ON loans(days_past_due);
