
from app.agents.mule_log_analyzer import MuleLogAnalyzer


SAMPLE_LOG = """
2026-11-26 10:15:01 INFO [main] org.mule.runtime INFO: Application starting
2026-11-26 10:15:03 INFO [main] org.mule.runtime INFO: Application started successfully
2026-11-26 10:16:10 WARN [worker-1] org.mule.runtime WARN: Retry attempt in progress
2026-11-26 10:17:20 ERROR [worker-2] org.mule.runtime ERROR: DB:CONNECTIVITY Unable to connect to database
java.sql.SQLException: Connection refused
    at org.postgresql.Driver.connect(Driver.java:123)
Caused by: java.net.ConnectException: Connection refused
    at java.net.Socket.connect(Socket.java:456)
2026-11-26 10:18:30 ERROR [worker-3] org.mule.runtime ERROR: HTTP:TIMEOUT Request timed out
2026-11-26 10:19:40 ERROR [worker-4] org.mule.runtime ERROR: MULE:EXPRESSION DataWeave expression failed
java.lang.NullPointerException: Cannot invoke method on null
    at com.example.Transform.execute(Transform.java:45)
2026-11-26 10:20:50 FATAL [main] org.mule.runtime FATAL: Application startup failed
"""


def run_tests():

    analyzer = MuleLogAnalyzer()

    result = analyzer.analyze_content(
        SAMPLE_LOG,
        "sample-mule-runtime.log"
    )

    print("=" * 60)
    print("MADA STEP 7.2 - LOG ANALYZER TEST")
    print("=" * 60)

    print("\nTotal lines:")
    print(result["total_lines"])

    print("\nParsed entries:")
    print(result["parsed_entries"])

    print("\nLog level summary:")
    print(result["log_level_summary"])

    print("\nTotal findings:")
    print(result["total_findings"])

    print("\nSeverity summary:")
    print(result["severity_summary"])

    print("\nDetected error codes:")

    detected_codes = []

    for finding in result["findings"]:

        detected_codes.extend(
            finding["mule_error_codes"]
        )

    print(sorted(set(detected_codes)))

    print("\nDetected Java exceptions:")

    detected_exceptions = []

    for finding in result["findings"]:

        detected_exceptions.extend(
            finding["java_exceptions"]
        )

    print(sorted(set(detected_exceptions)))

    print("\nDetailed report:")
    print(analyzer.get_report())

    # Basic validation checks.

    assert result["total_findings"] >= 4

    assert "ERROR" in result["log_level_summary"]

    assert "FATAL" in result["log_level_summary"]

    assert "DB:CONNECTIVITY" in detected_codes

    assert "HTTP:TIMEOUT" in detected_codes

    assert "MULE:EXPRESSION" in detected_codes

    assert any(
        "NullPointerException" in item
        for item in detected_exceptions
    )

    print("\nALL BASIC TESTS PASSED")


if __name__ == "__main__":
    run_tests()
