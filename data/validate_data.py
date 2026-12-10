from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data" / "raw"

customers = pd.read_csv(DATA_DIR / "customers.csv")
loans = pd.read_csv(DATA_DIR / "loans.csv")

print("\n========== DATA VALIDATION ==========")

# 1. Record counts
print("\n1. Record Counts")
print("Customers:", len(customers))
print("Loans:", len(loans))

# 2. Duplicate checks
print("\n2. Duplicate Checks")
print("Duplicate customer IDs:", customers["customer_id"].duplicated().sum())
print("Duplicate loan IDs:", loans["loan_id"].duplicated().sum())

# 3. Missing values
print("\n3. Missing Values")
print("Customer missing values:", customers.isnull().sum().sum())
print("Loan missing values:", loans.isnull().sum().sum())

# 4. Foreign key integrity
print("\n4. Foreign Key Integrity")
invalid_customer_ids = ~loans["customer_id"].isin(
    customers["customer_id"]
)
print("Invalid customer references:", invalid_customer_ids.sum())

# 5. Numeric range checks
print("\n5. Numeric Range Checks")
print("Negative outstanding balances:",
      (loans["outstanding_balance"] < 0).sum())

print("Invalid PD values:",
      (~loans["probability_of_default"].between(0, 1)).sum())

print("Invalid LGD values:",
      (~loans["loss_given_default"].between(0, 1)).sum())

print("Invalid default flags:",
      (~loans["default_flag"].isin([0, 1])).sum())

# 6. Default distribution
print("\n6. Default Distribution")
print(loans["default_flag"].value_counts(normalize=True))

# 7. Default rate by delinquency
print("\n7. Default Rate by Days Past Due")
print(
    loans.groupby("days_past_due")["default_flag"]
    .agg(["count", "mean"])
)

print("\n========== VALIDATION COMPLETED ==========")
