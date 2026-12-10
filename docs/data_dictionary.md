# Synthetic Financial Portfolio Data Dictionary

## Overview

The project uses synthetic financial portfolio data.
No real customer information is included.

## customers Table

- customer_id: Unique customer identifier.
- customer_type: Individual or Business.
- industry: Customer industry.
- region: Geographic region.
- annual_income: Annual income.
- credit_score: Synthetic credit score.

## loans Table

- loan_id: Unique loan identifier.
- customer_id: Customer foreign key.
- loan_type: Loan category.
- origination_date: Loan origination date.
- maturity_date: Loan maturity date.
- principal_amount: Original principal.
- outstanding_balance: Current outstanding balance.
- interest_rate: Annual interest rate.
- days_past_due: Days past due.
- collateral_value: Estimated collateral value.
- probability_of_default: Synthetic PD estimate.
- loss_given_default: Synthetic LGD estimate.
- default_flag: Synthetic default outcome.

## Risk Calculations

Expected Loss = EAD × PD × LGD

For this project, outstanding_balance is used as a
simplified EAD proxy.

## Data Limitations

- All records are synthetic.
- PD and LGD are illustrative estimates.
- This dataset is not suitable for real lending decisions.
