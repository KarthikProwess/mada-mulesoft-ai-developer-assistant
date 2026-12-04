
import re
from pathlib import Path
from collections import Counter


class MuleLogAnalyzer:
    """
    MADA Mule Runtime Log Analyzer.

    Responsibilities:
    - Parse Mule runtime log entries.
    - Identify log levels.
    - Extract Mule error codes.
    - Extract Java exceptions.
    - Group stack traces.
    - Detect potential runtime issues.
    - Generate troubleshooting recommendations.
    - Produce a readable analysis report.

    This analyzer is read-only.
    It does not execute Mule applications or modify project files.
    """

    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

    # Sensitive values are redacted before parsing so they cannot flow into
    # entries, findings, evidence, reports, or the AI analysis context.
    REDACTED = "[REDACTED]"

    PRIVATE_KEY_PATTERN = re.compile(
        r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----.*?"
        r"-----END [A-Z0-9 ]*PRIVATE KEY-----",
        re.IGNORECASE | re.DOTALL
    )

    AUTH_HEADER_PATTERN = re.compile(
        r"(?i)(\b(?:authorization|proxy-authorization)\s*[:=]\s*)"
        r"(?:bearer|basic)\s+[A-Za-z0-9._~+/=-]+"
    )

    BEARER_PATTERN = re.compile(
        r"(?i)\bBearer\s+[A-Za-z0-9._~+/=-]+"
    )

    BASIC_AUTH_PATTERN = re.compile(
        r"(?i)\bBasic\s+[A-Za-z0-9+/=]+"
    )

    SECRET_ASSIGNMENT_PATTERN = re.compile(
        r"""(?ix)
        (["']?
        (?:password|passwd|pwd|secret|client_secret|clientsecret|
           api_key|apikey|access_token|refresh_token|id_token|
           auth_token|token|private_key|credential|credentials)
        ["']?\s*[:=]\s*)
        (["'][^"'\r\n]*["']|[^\s,;}\]]+)
        """
    )

    URL_CREDENTIAL_PATTERN = re.compile(
        r"(?i)(://[^:/@\s]+:)[^@/\s]+(@)"
    )

    JWT_PATTERN = re.compile(
        r"\beyJ[A-Za-z0-9_-]{5,}\.[A-Za-z0-9_-]{5,}"
        r"(?:\.[A-Za-z0-9_-]{5,})?\b"
    )

    AWS_ACCESS_KEY_PATTERN = re.compile(
        r"\bAKIA[0-9A-Z]{16}\b"
    )

    EMAIL_PATTERN = re.compile(
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
    )

    @classmethod
    def redact_sensitive_data(cls, content):
        """Redact common secrets and email addresses from log text."""

        if not isinstance(content, str):
            raise TypeError("Log content must be a string.")

        redacted = cls.PRIVATE_KEY_PATTERN.sub(
            cls.REDACTED, content
        )

        redacted = cls.AUTH_HEADER_PATTERN.sub(
            lambda match: match.group(1) + cls.REDACTED,
            redacted
        )

        redacted = cls.BEARER_PATTERN.sub(
            "Bearer " + cls.REDACTED,
            redacted
        )

        redacted = cls.BASIC_AUTH_PATTERN.sub(
            "Basic " + cls.REDACTED,
            redacted
        )

        redacted = cls.SECRET_ASSIGNMENT_PATTERN.sub(
            lambda match: match.group(1) + cls.REDACTED,
            redacted
        )

        redacted = cls.URL_CREDENTIAL_PATTERN.sub(
            lambda match: (
                match.group(1) + cls.REDACTED + match.group(2)
            ),
            redacted
        )

        redacted = cls.JWT_PATTERN.sub(
            cls.REDACTED, redacted
        )

        redacted = cls.AWS_ACCESS_KEY_PATTERN.sub(
            cls.REDACTED, redacted
        )

        redacted = cls.EMAIL_PATTERN.sub(
            cls.REDACTED, redacted
        )

        return redacted

    # ---------------------------------------------------------
    # 1. Log patterns
    # ---------------------------------------------------------

    # Timestamp-first format:
    # 2026-12-03 10:00:00,000 INFO [main] logger: message

    LOG_PATTERN = re.compile(
        r"^(?P<timestamp>\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2}"
        r"(?:[.,]\d+)?)\s+"
        r"(?P<level>TRACE|DEBUG|INFO|WARN|ERROR|FATAL)\s+"
        r"(?:\[(?P<thread>[^\]]+)\]\s+)?"
        r"(?P<logger>[\w.$:-]+)"
        r"(?:\s*[:\-]\s*|\s+)?"
        r"(?P<message>.*)$",
        re.IGNORECASE
    )

    # Level-first format:
    # INFO 2026-12-03 10:00:00,000 [main] logger: message

    LEVEL_FIRST_LOG_PATTERN = re.compile(
        r"^(?P<level>TRACE|DEBUG|INFO|WARN|ERROR|FATAL)\s+"
        r"(?P<timestamp>\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2}"
        r"(?:[.,]\d+)?)\s+"
        r"(?:\[(?P<thread>[^\]]+)\]\s+)?"
        r"(?P<logger>[\w.$:-]+)"
        r"(?:\s*[:\-]\s*|\s+)?"
        r"(?P<message>.*)$",
        re.IGNORECASE
    )

    MULE_ERROR_PATTERN = re.compile(
        r"\b([A-Z][A-Z0-9_]*:[A-Z][A-Z0-9_]*)\b"
    )

    JAVA_EXCEPTION_PATTERN = re.compile(
        r"\b((?:[\w$]+\.)*[\w$]+(?:Exception|Error))\b"
    )

    CAUSE_PATTERN = re.compile(
        r"^\s*Caused by:\s*(.+)$",
        re.IGNORECASE
    )

    def __init__(self):
        self.analysis_result = {}

    # ---------------------------------------------------------
    # 2. Parse individual log lines
    # ---------------------------------------------------------

    def parse_log_line(self, line, line_number=None):
        """
        Parse timestamp-first and level-first Mule runtime log lines.
        """

        cleaned_line = line.strip().lstrip("\ufeff").strip()

        # First try timestamp-first format.
        match = self.LOG_PATTERN.match(cleaned_line)

        # If timestamp-first parsing fails, try level-first format.
        if not match:
            match = self.LEVEL_FIRST_LOG_PATTERN.match(
                cleaned_line
            )

        if not match:
            return None

        data = match.groupdict()

        return {
            "line_number": line_number,
            "timestamp": data.get("timestamp"),
            "level": data.get("level", "").upper(),
            "thread": data.get("thread"),
            "logger": data.get("logger"),
            "message": data.get("message", "").strip(),
            "stack_trace": "",
            "mule_errors": [],
            "mule_error_codes": [],
            "java_exceptions": [],
            "causes": [],
            "recommendations": []
        }

    # ---------------------------------------------------------
    # 3. Extract Mule error codes
    # ---------------------------------------------------------

    def extract_mule_errors(self, text):
        """Extract Mule error codes such as DB:CONNECTIVITY."""

        if not text:
            return []

        return list(dict.fromkeys(
            self.MULE_ERROR_PATTERN.findall(text)
        ))

    # ---------------------------------------------------------
    # 4. Extract Java exceptions
    # ---------------------------------------------------------

    def extract_java_exceptions(self, text):
        """
        Extract Java exceptions and errors.

        Examples:
        java.sql.SQLException
        java.net.ConnectException
        java.lang.NullPointerException
        java.lang.OutOfMemoryError
        """

        if not text:
            return []

        matches = self.JAVA_EXCEPTION_PATTERN.findall(text)

        return list(dict.fromkeys(matches))

    # ---------------------------------------------------------
    # 5. Generate recommendations
    # ---------------------------------------------------------

    def generate_recommendations(self, error_codes, exceptions):
        """Generate recommendations based on detected evidence."""

        recommendations = []

        for error_code in error_codes:

            if error_code == "DB:CONNECTIVITY":
                recommendations.append(
                    "Check database host, port, credentials, SSL "
                    "settings and network connectivity."
                )

            elif error_code == "HTTP:CONNECTIVITY":
                recommendations.append(
                    "Check the target service URL, DNS resolution, "
                    "network connectivity and firewall settings."
                )

            elif error_code == "HTTP:TIMEOUT":
                recommendations.append(
                    "Check target service response time, request timeout "
                    "and network latency."
                )

            elif error_code == "MULE:EXPRESSION":
                recommendations.append(
                    "Inspect the DataWeave expression, input payload, "
                    "variable references and data types."
                )

            elif error_code == "MULE:RETRY_EXHAUSTED":
                recommendations.append(
                    "Inspect the retry configuration and investigate "
                    "why the operation failed on repeated attempts."
                )

        for exception in exceptions:

            if "NullPointerException" in exception:
                recommendations.append(
                    "Check for null values before accessing object "
                    "properties or invoking methods."
                )

            elif "ClassNotFoundException" in exception:
                recommendations.append(
                    "Check whether the required Java class or dependency "
                    "is available in the application classpath."
                )

            elif "OutOfMemoryError" in exception:
                recommendations.append(
                    "Investigate memory consumption, payload sizes, "
                    "streaming configuration and JVM memory settings."
                )

            elif "ConnectException" in exception:
                recommendations.append(
                    "Check whether the target host and port are reachable "
                    "and whether the remote service is running."
                )

        if not recommendations:
            recommendations.append(
                "Inspect the complete log entry and surrounding runtime "
                "logs to identify the root cause."
            )

        return list(dict.fromkeys(recommendations))

    # ---------------------------------------------------------
    # 6. Enrich parsed log entries
    # ---------------------------------------------------------

    def enrich_log_entry(self, entry):
        """
        Extract Mule errors and Java exceptions from:
        - Logger
        - Log message
        - Grouped stack trace

        Including logger prevents Mule error codes from being missed
        when the parser captures them in the logger field.
        """

        logger = entry.get("logger", "")
        message = entry.get("message", "")
        stack_trace = entry.get("stack_trace", "")

        combined_text = (
            f"{logger}\n"
            f"{message}\n"
            f"{stack_trace}"
        )

        error_codes = self.extract_mule_errors(
            combined_text
        )

        exceptions = self.extract_java_exceptions(
            combined_text
        )

        entry["mule_errors"] = error_codes
        entry["mule_error_codes"] = error_codes
        entry["java_exceptions"] = exceptions

        entry["recommendations"] = self.generate_recommendations(
            error_codes,
            exceptions
        )

        return entry

    # ---------------------------------------------------------
    # 7. Group stack trace lines
    # ---------------------------------------------------------

    def group_stack_traces(self, lines):
        """
        Attach non-timestamped lines to the preceding log entry.

        This captures stack trace frames and Caused by sections.
        """

        entries = []

        for line_number, line in enumerate(lines, start=1):

            parsed_entry = self.parse_log_line(
                line,
                line_number
            )

            if parsed_entry:

                if entries:
                    self.enrich_log_entry(entries[-1])

                entries.append(parsed_entry)

            elif entries and line.strip():

                previous_entry = entries[-1]

                if previous_entry["stack_trace"]:
                    previous_entry["stack_trace"] += "\n"

                previous_entry["stack_trace"] += line

                cause_match = self.CAUSE_PATTERN.match(line)

                if cause_match:
                    previous_entry["causes"].append(
                        cause_match.group(1).strip()
                    )

        if entries:
            self.enrich_log_entry(entries[-1])

        return entries

    # ---------------------------------------------------------
    # 8. Build evidence
    # ---------------------------------------------------------

    def build_evidence(self, entry):
        """Build evidence from the original log entry."""

        timestamp = entry.get("timestamp", "")
        level = entry.get("level", "")
        thread = entry.get("thread") or ""
        logger = entry.get("logger") or ""
        message = entry.get("message", "")

        thread_text = f"[{thread}] " if thread else ""

        return (
            f"{timestamp} {level} "
            f"{thread_text}{logger} {message}"
        ).strip()

    # ---------------------------------------------------------
    # 9. Detect issues
    # ---------------------------------------------------------

    def detect_issues(self, entries):
        """
        Generate findings from WARN, ERROR and FATAL entries.

        Findings are based on evidence extracted from the logs.
        """

        findings = []
        issue_number = 1

        for entry in entries:

            level = entry.get("level", "")

            if level not in ("WARN", "ERROR", "FATAL"):
                continue

            error_codes = entry.get("mule_errors", [])
            exceptions = entry.get("java_exceptions", [])

            if level == "WARN" and not error_codes and not exceptions:
                continue

            if level == "FATAL":
                severity = "CRITICAL"

            elif level == "ERROR":
                severity = "HIGH"

            else:
                severity = "MEDIUM"

            finding = {
                "id": f"MADA-LOG-{issue_number:03d}",
                "severity": severity,
                "level": level,
                "line_number": entry.get("line_number"),
                "timestamp": entry.get("timestamp"),
                "thread": entry.get("thread"),
                "logger": entry.get("logger"),
                "message": entry.get("message"),

                # Both field names are provided for compatibility.
                "mule_errors": error_codes,
                "mule_error_codes": error_codes,

                "java_exceptions": exceptions,
                "causes": entry.get("causes", []),
                "stack_trace": entry.get("stack_trace", ""),
                "evidence": self.build_evidence(entry),
                "recommendations": entry.get("recommendations", [])
            }

            findings.append(finding)
            issue_number += 1

        return findings

    # ---------------------------------------------------------
    # 10. Analyze log content
    # ---------------------------------------------------------

    def analyze_content(self, content, source="memory"):
        """Analyze log content supplied as a string."""

        if not isinstance(content, str):
            raise TypeError("Log content must be a string.")

        if len(content.encode("utf-8")) > self.MAX_FILE_SIZE:
            raise ValueError(
                "Log content exceeds the maximum allowed size of 10 MB."
            )

        # Redact before parsing. Every downstream artifact is therefore
        # built from protected text rather than the original raw log.
        content = self.redact_sensitive_data(content)

        lines = content.splitlines()

        entries = self.group_stack_traces(lines)
        findings = self.detect_issues(entries)

        level_summary = Counter(
            entry["level"] for entry in entries
        )

        severity_summary = Counter(
            finding["severity"] for finding in findings
        )

        all_error_codes = sorted({
            error
            for entry in entries
            for error in entry.get("mule_errors", [])
        })

        all_exceptions = sorted({
            exception
            for entry in entries
            for exception in entry.get("java_exceptions", [])
        })

        result = {
            "source": source,
            "total_lines": len(lines),
            "parsed_entries": len(entries),
            "log_level_summary": dict(level_summary),
            "total_findings": len(findings),
            "severity_summary": dict(severity_summary),
            "detected_error_codes": all_error_codes,
            "detected_java_exceptions": all_exceptions,
            "entries": entries,
            "findings": findings,
            "note": (
                "This analysis is based on log evidence. "
                "Recommendations are potential troubleshooting steps, "
                "not confirmation of the actual root cause."
            )
        }

        self.analysis_result = result

        return result

    # ---------------------------------------------------------
    # 11. Analyze a log file
    # ---------------------------------------------------------

    def analyze_file(self, file_path):
        """Read and analyze a .log or .txt file."""

        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(
                f"Log file not found: {path}"
            )

        if not path.is_file():
            raise ValueError(
                f"Provided path is not a file: {path}"
            )

        if path.suffix.lower() not in (".log", ".txt"):
            raise ValueError(
                "Only .log and .txt files are supported."
            )

        if path.stat().st_size > self.MAX_FILE_SIZE:
            raise ValueError(
                "Log file exceeds the maximum allowed size of 10 MB."
            )

        content = path.read_text(
            encoding="utf-8",
            errors="replace"
        )

        return self.analyze_content(
            content,
            source=path.name
        )

    # ---------------------------------------------------------
    # 12. Generate readable report
    # ---------------------------------------------------------

    def get_report(self, result=None):
        """Generate a human-readable analysis report."""

        if result is None:
            result = self.analysis_result

        if not result:
            return "No log analysis results available."

        report = []

        report.append("MADA MULE RUNTIME LOG ANALYSIS")
        report.append("=" * 55)

        report.append(f"Source: {result['source']}")
        report.append(f"Total lines: {result['total_lines']}")
        report.append(f"Parsed entries: {result['parsed_entries']}")
        report.append(f"Total findings: {result['total_findings']}")

        report.append("")
        report.append("LOG LEVEL SUMMARY")
        report.append("-" * 30)

        for level, count in result["log_level_summary"].items():
            report.append(f"{level}: {count}")

        report.append("")
        report.append("DETECTED ISSUES")
        report.append("-" * 30)

        for finding in result["findings"]:

            report.append("")
            report.append(f"ID: {finding['id']}")
            report.append(f"Severity: {finding['severity']}")
            report.append(f"Line: {finding['line_number']}")
            report.append(f"Message: {finding['message']}")

            report.append(
                f"Mule errors: {finding['mule_error_codes']}"
            )

            report.append(
                f"Java exceptions: {finding['java_exceptions']}"
            )

            if finding["causes"]:
                report.append(f"Causes: {finding['causes']}")

            report.append(f"Evidence: {finding['evidence']}")

            if finding["stack_trace"]:
                report.append("Stack trace:")
                report.append(finding["stack_trace"])

            report.append("Recommendations:")

            for recommendation in finding["recommendations"]:
                report.append(f"  - {recommendation}")

        report.append("")
        report.append("ANALYSIS LIMITATION")
        report.append("-" * 30)
        report.append(result["note"])

        return "\n".join(report)


# -------------------------------------------------------------
# 13. Command-line execution
# -------------------------------------------------------------

if __name__ == "__main__":

    import argparse

    parser = argparse.ArgumentParser(
        description="MADA Mule Runtime Log Analyzer"
    )

    parser.add_argument(
        "log_file",
        help="Path to a Mule runtime .log or .txt file"
    )

    args = parser.parse_args()

    analyzer = MuleLogAnalyzer()

    try:
        analysis = analyzer.analyze_file(args.log_file)
        print(analyzer.get_report(analysis))

    except Exception as error:
        print(f"Log analysis failed: {error}")
