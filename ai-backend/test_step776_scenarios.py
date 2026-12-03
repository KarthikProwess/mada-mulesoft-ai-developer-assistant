
import copy
import json

from app.agents.mule_log_analyzer import MuleLogAnalyzer
from app.agents.debugging_recommendation_agent import (
    DebuggingRecommendationAgent
)


def run_scenario(name, log_line, expected_rule):
    """
    Run one log scenario and validate its debugging recommendation.

    expected_rule:
        Known rule name -> Expect a matched recommendation.
        FALLBACK        -> Expect an unmatched finding with fallback guidance.
        None            -> Expect no findings or recommendations.
    """

    analyzer = MuleLogAnalyzer()
    recommendation_agent = DebuggingRecommendationAgent()

    analysis = analyzer.analyze_content(
        log_line,
        source=f"{name}.log"
    )

    # Keep a copy to verify that the recommendation agent
    # does not modify the original static analysis findings.
    original_findings = copy.deepcopy(analysis["findings"])

    recommendation_result = recommendation_agent.analyze(analysis)

    assert analysis["findings"] == original_findings, (
        f"{name}: Original analysis findings were modified"
    )

    recommendations = recommendation_result.get(
        "recommendations", []
    )

    # -----------------------------------------------------
    # Scenario 1: Unknown error fallback
    # -----------------------------------------------------

    if expected_rule == "FALLBACK":

        assert analysis["total_findings"] == 1, (
            f"{name}: Expected one finding"
        )

        assert recommendation_result.get(
            "findings_without_matched_rules"
        ) == 1, (
            f"{name}: Expected one unmatched finding"
        )

        finding_id = analysis["findings"][0]["id"]

        fallback = next(
            (
                item
                for item in recommendations
                if item.get("finding_id") == finding_id
            ),
            None
        )

        assert fallback is not None, (
            f"{name}: Fallback recommendation missing"
        )

        assert not fallback.get("matched_rules"), (
            f"{name}: Unexpected matched rule"
        )

        assert fallback.get("troubleshooting_steps"), (
            f"{name}: Fallback troubleshooting steps missing"
        )

        assert fallback.get("note"), (
            f"{name}: Fallback explanation missing"
        )

        print(f"PASS: {name} -> Generic fallback")
        return

    # -----------------------------------------------------
    # Scenario 2: INFO-only log
    # -----------------------------------------------------

    if expected_rule is None:

        assert analysis["total_findings"] == 0, (
            f"{name}: Expected zero findings"
        )

        assert len(recommendations) == 0, (
            f"{name}: Unexpected recommendations"
        )

        print(f"PASS: {name}")
        return

    # -----------------------------------------------------
    # Scenario 3: Known debugging rule
    # -----------------------------------------------------

    matched = [
        item
        for item in recommendations
        if expected_rule in item.get("matched_rules", [])
    ]

    assert matched, (
        f"{name}: Expected rule '{expected_rule}' was not matched"
    )

    recommendation = matched[0]

    assert recommendation.get("possible_causes"), (
        f"{name}: Possible causes missing"
    )

    assert recommendation.get("components_to_inspect"), (
        f"{name}: Components to inspect missing"
    )

    assert recommendation.get("troubleshooting_steps"), (
        f"{name}: Troubleshooting steps missing"
    )

    assert recommendation.get("verification_steps"), (
        f"{name}: Verification steps missing"
    )

    assert recommendation.get("note"), (
        f"{name}: Hypothesis limitation note missing"
    )

    print(f"PASS: {name} -> {expected_rule}")


def test_redaction():
    """
    Verify that sensitive information is redacted
    before analysis results are generated.
    """

    analyzer = MuleLogAnalyzer()

    secret = "MADA_TEST_SECRET_987654"
    email = "test@example.com"

    content = (
        "2026-12-03 10:30:04 ERROR Database "
        f"password={secret} "
        f"user={email} "
        "DB:CONNECTIVITY"
    )

    result = analyzer.analyze_content(
        content,
        source="redaction-test.log"
    )

    serialized = json.dumps(result)

    assert secret not in serialized, (
        "Password was exposed in analysis result"
    )

    assert email not in serialized, (
        "Email address was exposed in analysis result"
    )

    assert "[REDACTED]" in serialized, (
        "Redaction marker was not found"
    )

    print("PASS: Sensitive data redaction")


def main():

    print("\n========== STEP 7.7.6 SCENARIO TESTS ==========\n")

    scenarios = [

        # Database errors
        (
            "Database connectivity",
            "2026-12-03 10:30:04 ERROR DB:CONNECTIVITY",
            "DB:CONNECTIVITY"
        ),

        (
            "SQL exception",
            "2026-12-03 10:30:05 ERROR Database "
            "java.sql.SQLException: Connection refused",
            "SQLException"
        ),

        # HTTP errors
        (
            "HTTP connectivity",
            "2026-12-03 10:30:06 ERROR HTTP:CONNECTIVITY",
            "HTTP:CONNECTIVITY"
        ),

        (
            "HTTP timeout",
            "2026-12-03 10:30:07 ERROR HTTP:TIMEOUT",
            "HTTP:TIMEOUT"
        ),

        # Mule runtime errors
        (
            "DataWeave expression",
            "2026-12-03 10:30:08 ERROR MULE:EXPRESSION",
            "MULE:EXPRESSION"
        ),

        (
            "Retry exhausted",
            "2026-12-03 10:30:09 ERROR MULE:RETRY_EXHAUSTED",
            "MULE:RETRY_EXHAUSTED"
        ),

        # Java exceptions
        (
            "Null pointer exception",
            "2026-12-03 10:30:10 ERROR Application "
            "java.lang.NullPointerException: Unexpected null",
            "NullPointerException"
        ),

        (
            "Missing Java class",
            "2026-12-03 10:30:11 ERROR Application "
            "java.lang.ClassNotFoundException: MissingClass",
            "ClassNotFoundException"
        ),

        (
            "Out of memory",
            "2026-12-03 10:30:12 ERROR Application "
            "java.lang.OutOfMemoryError: Java heap space",
            "OutOfMemoryError"
        ),

        # Unknown error
        (
            "Unknown error fallback",
            "2026-12-03 10:30:13 ERROR Application "
            "UNKNOWN_RUNTIME_FAILURE",
            "FALLBACK"
        ),

        # No error
        (
            "INFO-only log",
            "2026-12-03 10:30:14 INFO Application "
            "Application started successfully",
            None
        )
    ]

    passed = 0
    total = len(scenarios) + 1

    for name, log_line, expected_rule in scenarios:

        run_scenario(
            name,
            log_line,
            expected_rule
        )

        passed += 1

    # Sensitive data protection test
    test_redaction()
    passed += 1

    print("\n========== TEST SUMMARY ==========")
    print(f"Total tests: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {total - passed}")

    assert passed == total, (
        "One or more Step 7.7.6 tests failed"
    )

    print("\nAll Step 7.7.6 scenarios passed successfully!")


if __name__ == "__main__":
    main()
