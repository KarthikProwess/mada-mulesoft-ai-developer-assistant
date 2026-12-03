
"""
MADA Debugging Recommendation Agent

Generates structured, rule-based troubleshooting recommendations
from MuleLogAnalyzer findings.

Features:
- Recognizes MuleSoft error codes.
- Recognizes common Java exceptions.
- Generates possible causes.
- Identifies Mule components to inspect.
- Provides ordered troubleshooting steps.
- Provides verification steps.
- Assigns evidence-based confidence.
- Does not modify original analyzer findings.
- Does not modify Mule project files.
"""

class DebuggingRecommendationAgent:

    AGENT_VERSION = "1.0"

    # ---------------------------------------------------------
    # 1. MuleSoft error-code rules
    # ---------------------------------------------------------

    RULES = {

        "DB:CONNECTIVITY": {
            "possible_causes": [
                "The database service may be unavailable.",
                "The database hostname or port may be incorrect.",
                "Network routing or firewall rules may prevent connectivity.",
                "The JDBC URL or database connection properties may be incorrect.",
                "Database authentication or SSL configuration may be failing."
            ],

            "components_to_inspect": [
                "Database Connector operation",
                "Database global configuration",
                "JDBC connection URL and driver",
                "Runtime network and firewall settings",
                "Database TLS configuration"
            ],

            "troubleshooting_steps": [
                "Confirm that the database service is running.",
                "Verify the database hostname, port and database name.",
                "Verify the JDBC connection URL.",
                "Check network connectivity from the Mule runtime environment.",
                "Review database authentication and SSL settings without exposing credentials.",
                "Inspect database-side logs for additional errors."
            ],

            "verification_steps": [
                "Test connectivity from the same environment as the Mule runtime.",
                "Execute the affected Database Connector operation.",
                "Confirm that the connection succeeds and the error no longer appears."
            ]
        },

        "HTTP:CONNECTIVITY": {
            "possible_causes": [
                "The target HTTP service may be unavailable.",
                "The endpoint URL or port may be incorrect.",
                "DNS resolution may be failing.",
                "A firewall or proxy may be blocking the request.",
                "TLS certificate validation may be failing."
            ],

            "components_to_inspect": [
                "HTTP Request connector",
                "HTTP Request global configuration",
                "Target URL and endpoint",
                "Proxy configuration",
                "TLS context and truststore"
            ],

            "troubleshooting_steps": [
                "Verify that the target service is running.",
                "Check the endpoint URL, hostname and port.",
                "Check DNS resolution from the Mule runtime.",
                "Review proxy and firewall settings.",
                "Inspect TLS certificates if HTTPS is used.",
                "Review the underlying exception."
            ],

            "verification_steps": [
                "Call the endpoint from the Mule runtime network environment.",
                "Re-run the affected flow.",
                "Confirm that the target service returns the expected response."
            ]
        },

        "HTTP:TIMEOUT": {
            "possible_causes": [
                "The target service may be responding slowly.",
                "Network latency may be delaying the response.",
                "A downstream dependency may be overloaded.",
                "The configured response timeout may be too short for the operation."
            ],

            "components_to_inspect": [
                "HTTP Request connector",
                "HTTP response timeout",
                "Target service performance",
                "Downstream dependencies",
                "Retry and reconnection configuration"
            ],

            "troubleshooting_steps": [
                "Measure the target endpoint response time.",
                "Inspect Mule and target-service logs around the same timestamp.",
                "Check whether the delay is caused by network latency or service processing.",
                "Review the configured response timeout.",
                "Review retry behavior.",
                "Do not increase the timeout without first investigating the actual delay."
            ],

            "verification_steps": [
                "Repeat the request while measuring response duration.",
                "Confirm that normal requests complete within the configured timeout.",
                "Verify that retries do not create duplicate operations."
            ]
        },

        "MULE:EXPRESSION": {
            "possible_causes": [
                "A DataWeave expression may reference a missing value.",
                "The incoming payload may not have the expected structure.",
                "A variable or attribute may be unavailable.",
                "A type conversion may be receiving an unexpected value.",
                "A null value may not be handled correctly."
            ],

            "components_to_inspect": [
                "Transform Message component",
                "DataWeave script",
                "Payload and attributes",
                "Flow variables",
                "Upstream processors"
            ],

            "troubleshooting_steps": [
                "Identify the failing processor using the flow name and stack trace.",
                "Inspect the input payload structure.",
                "Check the fields referenced by the DataWeave expression.",
                "Look for missing fields and null values.",
                "Validate data types and type conversions.",
                "Test the expression with representative input.",
                "Inspect upstream transformations and variable assignments."
            ],

            "verification_steps": [
                "Test the expression with valid input.",
                "Test the expression with missing fields.",
                "Test the expression with null values.",
                "Run the affected flow and verify the output."
            ]
        },

        "MULE:RETRY_EXHAUSTED": {
            "possible_causes": [
                "The underlying dependency may continue failing.",
                "The retry policy may be exhausted before the dependency recovers.",
                "The error may be permanent rather than temporary.",
                "The retry scope may contain an operation that cannot succeed with the current input."
            ],

            "components_to_inspect": [
                "Until Successful scope",
                "Retry configuration",
                "Operation inside the retry scope",
                "Original exception and error type",
                "Idempotency safeguards"
            ],

            "troubleshooting_steps": [
                "Identify the original error from the first failed attempt.",
                "Determine whether the error is temporary or permanent.",
                "Review retry count and retry interval.",
                "Inspect the dependency involved in the failed operation.",
                "Check whether repeated attempts can cause duplicate side effects.",
                "Fix the underlying problem before changing retry settings."
            ],

            "verification_steps": [
                "Test with the dependency available.",
                "Test a controlled temporary failure.",
                "Confirm that retries follow the configured policy.",
                "Verify that successful recovery does not cause duplicate processing."
            ]
        }
    }

    # ---------------------------------------------------------
    # 2. Java exception rules
    # ---------------------------------------------------------

    EXCEPTION_RULES = {

        "SQLException": {
            "possible_causes": [
                "The database connection may have failed.",
                "The SQL statement may be invalid.",
                "The database may have rejected the operation because of permissions.",
                "A database constraint may have been violated.",
                "A transaction or database resource may have encountered an error."
            ],

            "components_to_inspect": [
                "Database Connector operation",
                "Database global configuration",
                "SQL query and input parameters",
                "Database service logs",
                "Database connection settings"
            ],

            "troubleshooting_steps": [
                "Inspect the complete SQLException message and nested causes.",
                "Identify whether the failure occurred during connection or query execution.",
                "Verify database availability and connection configuration.",
                "Validate the SQL statement and parameter types.",
                "Check database permissions and constraints without exposing credentials.",
                "Inspect database-side logs for additional evidence."
            ],

            "verification_steps": [
                "Test the database connection from the Mule runtime environment.",
                "Execute the SQL operation with representative test data.",
                "Confirm that the operation completes without SQLException."
            ]
        },

        "NullPointerException": {
            "possible_causes": [
                "Code may be accessing a property on a null object.",
                "An expected payload field may be missing.",
                "A variable or Java method result may be null."
            ],

            "components_to_inspect": [
                "DataWeave expressions",
                "Transform Message components",
                "Java module or custom Java code",
                "Upstream processors",
                "Flow variables"
            ],

            "troubleshooting_steps": [
                "Use the stack trace to identify the failing application code.",
                "Inspect the value before it is accessed.",
                "Check whether the payload field or variable is null.",
                "Add appropriate null handling where required.",
                "Test with both present and absent values."
            ],

            "verification_steps": [
                "Test with input containing the expected value.",
                "Test with the value missing or null.",
                "Confirm that the flow handles both scenarios correctly."
            ]
        },

        "ConnectException": {
            "possible_causes": [
                "The remote host may be unreachable.",
                "The target service may not be listening on the configured port.",
                "A firewall or proxy may block the connection.",
                "The hostname may not resolve correctly."
            ],

            "components_to_inspect": [
                "Connector hostname and port",
                "Target service availability",
                "Runtime network configuration",
                "Firewall and proxy settings"
            ],

            "troubleshooting_steps": [
                "Verify that the target service is running.",
                "Check whether it is listening on the expected port.",
                "Check hostname resolution.",
                "Check network access from the Mule runtime.",
                "Review firewall and proxy rules."
            ],

            "verification_steps": [
                "Test the connection from the Mule runtime environment.",
                "Re-run the affected operation.",
                "Confirm that the connection is established."
            ]
        },

        "ClassNotFoundException": {
            "possible_causes": [
                "A required Java class may be missing from the classpath.",
                "A Maven dependency may be missing.",
                "A dependency version or packaging configuration may be incorrect.",
                "The class name or package may be incorrect."
            ],

            "components_to_inspect": [
                "pom.xml dependencies",
                "Maven dependency tree",
                "Application packaging",
                "Runtime classloader configuration",
                "Java and connector dependencies"
            ],

            "troubleshooting_steps": [
                "Identify the exact missing class from the exception.",
                "Check whether its dependency is declared in pom.xml.",
                "Review dependency versions and exclusions.",
                "Check application packaging.",
                "Confirm compatibility with the Mule runtime and Java version."
            ],

            "verification_steps": [
                "Build the application.",
                "Confirm that the required dependency is packaged.",
                "Run the application in a test environment.",
                "Verify that the class-loading error is resolved."
            ]
        },

        "OutOfMemoryError": {
            "possible_causes": [
                "The application may be retaining too much data in memory.",
                "Large payloads may be creating memory pressure.",
                "Batch processing may be consuming excessive memory.",
                "A memory leak or unbounded collection may exist.",
                "Runtime memory allocation may be insufficient."
            ],

            "components_to_inspect": [
                "Runtime heap and memory metrics",
                "Large payload transformations",
                "Streaming configuration",
                "Batch jobs and aggregation steps",
                "Custom Java code"
            ],

            "troubleshooting_steps": [
                "Review runtime heap and garbage collection metrics.",
                "Inspect large payloads and memory-intensive transformations.",
                "Review streaming configuration.",
                "Inspect batch sizing and aggregation.",
                "Check custom code for unnecessary object retention.",
                "Do not increase heap size without first investigating memory consumption."
            ],

            "verification_steps": [
                "Repeat a representative workload.",
                "Monitor heap usage and garbage collection.",
                "Confirm that memory usage remains stable.",
                "Verify that the workload completes without memory exhaustion."
            ]
        }
    }

    # ---------------------------------------------------------
    # 3. Utility method
    # ---------------------------------------------------------

    @staticmethod
    def append_unique(target, values):
        """Append values without creating duplicates."""

        for value in values:
            if value and value not in target:
                target.append(value)

    # ---------------------------------------------------------
    # 4. Fallback recommendations
    # ---------------------------------------------------------

    def empty_guidance(self, finding):

        return {
            "finding_id": finding.get("id"),

            "severity": finding.get(
                "severity",
                "UNKNOWN"
            ),

            "matched_rules": [],

            "possible_causes": [
                "The available log evidence does not match a specific built-in rule.",
                "The underlying cause cannot be determined from this finding alone."
            ],

            "components_to_inspect": [
                "Affected Mule flow and processor, if identifiable",
                "Related Mule runtime logs",
                "Relevant connector configuration",
                "External dependency involved in the operation"
            ],

            "troubleshooting_steps": [
                "Inspect the complete redacted log entry.",
                "Review surrounding log events.",
                "Use the timestamp and thread to locate related activity.",
                "Inspect the relevant connector configuration.",
                "Compare the failing execution with a successful execution.",
                "Gather additional evidence before changing configuration."
            ],

            "verification_steps": [
                "Reproduce the scenario in a non-production environment.",
                "Confirm the suspected cause using additional evidence.",
                "Re-run the affected flow.",
                "Verify that the error no longer occurs."
            ],

            "confidence": "low",

            "evidence": finding.get(
                "evidence",
                ""
            ),

            "note": (
                "These are troubleshooting hypotheses, "
                "not a confirmed root cause."
            )
        }

    # ---------------------------------------------------------
    # 5. Generate recommendations for one finding
    # ---------------------------------------------------------

    def recommend_for_finding(self, finding):

        if not isinstance(finding, dict):
            raise TypeError(
                "Each finding must be a dictionary."
            )

        matched_rules = []
        possible_causes = []
        components = []
        troubleshooting_steps = []
        verification_steps = []

        error_codes = (
            finding.get("mule_error_codes")
            or finding.get("mule_errors")
            or []
        )

        exceptions = finding.get(
            "java_exceptions",
            []
        )

        # Match MuleSoft error codes.

        for error_code in error_codes:

            rule = self.RULES.get(error_code)

            if not rule:
                continue

            matched_rules.append(error_code)

            self.append_unique(
                possible_causes,
                rule["possible_causes"]
            )

            self.append_unique(
                components,
                rule["components_to_inspect"]
            )

            self.append_unique(
                troubleshooting_steps,
                rule["troubleshooting_steps"]
            )

            self.append_unique(
                verification_steps,
                rule["verification_steps"]
            )

        # Match Java exceptions.

        for exception in exceptions:

            simple_name = str(exception).rsplit(
                ".",
                1
            )[-1]

            rule = self.EXCEPTION_RULES.get(
                simple_name
            )

            if not rule:
                continue

            matched_rules.append(simple_name)

            self.append_unique(
                possible_causes,
                rule["possible_causes"]
            )

            self.append_unique(
                components,
                rule["components_to_inspect"]
            )

            self.append_unique(
                troubleshooting_steps,
                rule["troubleshooting_steps"]
            )

            self.append_unique(
                verification_steps,
                rule["verification_steps"]
            )

        # No known rules matched.

        if not matched_rules:
            return self.empty_guidance(finding)

        # Confidence represents rule specificity,
        # not certainty about the actual root cause.

        confidence = "medium"

        return {
            "finding_id": finding.get("id"),

            "severity": finding.get(
                "severity",
                "UNKNOWN"
            ),

            "matched_rules": list(
                dict.fromkeys(matched_rules)
            ),

            "possible_causes": possible_causes,

            "components_to_inspect": components,

            "troubleshooting_steps": troubleshooting_steps,

            "verification_steps": verification_steps,

            "confidence": confidence,

            "evidence": finding.get(
                "evidence",
                ""
            ),

            "note": (
                "These are troubleshooting hypotheses "
                "based on matched log evidence. "
                "They are not a confirmed root cause."
            )
        }

    # ---------------------------------------------------------
    # 6. Analyze all findings
    # ---------------------------------------------------------

    def analyze(self, analysis_result):

        if not isinstance(analysis_result, dict):
            raise TypeError(
                "analysis_result must be a dictionary."
            )

        findings = analysis_result.get(
            "findings",
            []
        )

        if not isinstance(findings, list):
            raise ValueError(
                "analysis_result.findings must be a list."
            )

        recommendations = []

        for finding in findings:

            recommendation = self.recommend_for_finding(
                finding
            )

            recommendations.append(
                recommendation
            )

        matched_count = sum(
            1
            for item in recommendations
            if item["matched_rules"]
        )

        unmatched_count = (
            len(recommendations) - matched_count
        )

        return {

            "agent": "DebuggingRecommendationAgent",

            "agent_version": self.AGENT_VERSION,

            "source": analysis_result.get(
                "source",
                "unknown"
            ),

            "total_findings": len(findings),

            "recommendations_generated": len(
                recommendations
            ),

            "findings_with_matched_rules": matched_count,

            "findings_without_matched_rules": unmatched_count,

            "recommendations": recommendations,

            "note": (
                "Recommendations are evidence-based troubleshooting guidance. "
                "Possible causes are hypotheses and must be verified. "
                "No project files or runtime settings were modified."
            )
        }
