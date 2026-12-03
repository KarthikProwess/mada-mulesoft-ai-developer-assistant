
from app.stdlib_server import analyze_log_content


def main():

    sample_log = """
2026-12-03 10:30:04 ERROR DB:CONNECTIVITY
2026-12-03 10:30:05 ERROR Database java.sql.SQLException: Connection refused
"""

    result = analyze_log_content(
        "database-test.log",
        sample_log
    )

    print("\n========== STATIC ANALYSIS ==========")

    print("Total findings:", result["total_findings"])

    for finding in result["findings"]:
        print("Error codes:", finding["mule_error_codes"])
        print("Java exceptions:", finding["java_exceptions"])

    print("\n========== DEBUGGING RECOMMENDATIONS ==========")

    debugging = result["debugging_recommendations"]

    print(
        "Matched findings:",
        debugging["findings_with_matched_rules"]
    )

    print(
        "Unmatched findings:",
        debugging["findings_without_matched_rules"]
    )

    for recommendation in debugging["recommendations"]:

        print("\nMatched rules:")
        print(recommendation["matched_rules"])

        print("\nPossible causes:")

        for cause in recommendation["possible_causes"]:
            print("-", cause)

        print("\nComponents to inspect:")

        for component in recommendation["components_to_inspect"]:
            print("-", component)

        print("\nTroubleshooting steps:")

        for step in recommendation["troubleshooting_steps"]:
            print("-", step)

        print("\nVerification steps:")

        for step in recommendation["verification_steps"]:
            print("-", step)

    # Assertions
    assert result["total_findings"] == 2

    assert "DB:CONNECTIVITY" in (
        result["findings"][0]["mule_error_codes"]
    )

    assert "SQLException" in (
        result["findings"][1]["java_exceptions"][0]
    )

    assert (
        debugging["findings_with_matched_rules"] == 2
    )

    assert (
        debugging["findings_without_matched_rules"] == 0
    )

    print("\nPASS: Static analysis works.")
    print("PASS: DB:CONNECTIVITY extracted from logger.")
    print("PASS: SQLException detected.")
    print("PASS: Debugging agent integrated.")
    print("PASS: Recommendations generated for both findings.")


if __name__ == "__main__":
    main()
