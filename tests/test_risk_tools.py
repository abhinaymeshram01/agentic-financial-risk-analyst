from tools.risk_tools import calculate_expected_loss, calculate_portfolio_expected_loss, calculate_stress_scenario, get_expected_loss_by_loan_type, get_complete_risk_summary
import json

def test_expected_loss():
    pd = 0.10
    lgd = 0.45
    ead = 1000000

    result = calculate_expected_loss(pd, lgd, ead)

    print("\n========== EXPECTED CREDIT LOSS ==========")
    print(f"PD: {pd * 100}%")
    print(f"LGD: {lgd * 100}%")
    print(f"EAD: ₹{ead:,.2f}")
    print(f"Expected Loss: ₹{result:,.2f}")

    assert result == 45000.00

def test_portfolio_expected_loss():
    result = calculate_portfolio_expected_loss()

    print("\n========== PORTFOLIO EXPECTED LOSS ==========")
    print(f"Portfolio Expected Loss: ₹{result:,.2f}")

    assert result >= 0

def test_stress_scenarios():
    baseline = calculate_stress_scenario(1.0)
    moderate = calculate_stress_scenario(1.5)
    severe = calculate_stress_scenario(2.0)

    print("\n========== PORTFOLIO STRESS TEST ==========")
    print(f"Baseline ECL:  ₹{baseline:,.2f}")
    print(f"Moderate ECL:  ₹{moderate:,.2f}")
    print(f"Severe ECL:    ₹{severe:,.2f}")

    print("\n========== ECL INCREASE ==========")
    print(f"Moderate increase: {((moderate / baseline) - 1) * 100:.2f}%")
    print(f"Severe increase:   {((severe / baseline) - 1) * 100:.2f}%")

    assert baseline > 0
    assert moderate >= baseline
    assert severe >= moderate

def test_expected_loss_by_loan_type():
    results = get_expected_loss_by_loan_type()

    print("\n========== EXPECTED LOSS BY LOAN TYPE ==========")

    total_expected_loss = 0

    for row in results:
        print(f"\nLoan Type: {row['loan_type']}")
        print(f"Total Loans: {row['total_loans']}")
        print(f"Expected Loss: ₹{row['expected_loss']:,.2f}")
        print(f"Average PD: {row['average_pd']:.2f}%")

        total_expected_loss += row["expected_loss"]

    print("\nTotal Expected Loss:", f"₹{total_expected_loss:,.2f}")

    assert len(results) == 4
    assert all(row["expected_loss"] >= 0 for row in results)

def test_complete_risk_summary():
    result = get_complete_risk_summary()

    print("\n========== COMPLETE RISK SUMMARY ==========")

    print(json.dumps(result, indent=4))

    assert result["portfolio_summary"]["total_loans"] == 8000
    assert result["portfolio_expected_loss"] > 0
    assert len(result["expected_loss_by_loan_type"]) == 4
    assert result["stress_scenarios"]["baseline"] > 0
    assert (
        result["stress_scenarios"]["moderate"]
        >= result["stress_scenarios"]["baseline"]
    )
    assert (
        result["stress_scenarios"]["severe"]
        >= result["stress_scenarios"]["moderate"]
    )

    print("\nComplete Risk Summary test passed!")

if __name__ == "__main__":
    test_expected_loss()
    test_portfolio_expected_loss()
    test_stress_scenarios()
    test_expected_loss_by_loan_type()
    test_complete_risk_summary()
    print("\nAll tests passed!")