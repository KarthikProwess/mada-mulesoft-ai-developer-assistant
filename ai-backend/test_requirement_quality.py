
import unittest

from app.agents.requirement_analysis_agent import (
    RequirementAnalysisAgent,
)
from app.schemas.requirement_schema import (
    create_requirement_specification,
)


class RequirementQualityTests(unittest.TestCase):

    def setUp(self):
        self.agent = RequirementAnalysisAgent()

    def make_specification(self, request, **overrides):
        data = create_requirement_specification(
            original_request=request,
            application_name="Employee Data Processor",
        )

        for key, value in overrides.items():
            data[key] = value

        return self.agent._validate_and_normalize(data, request)

    def test_duplicate_sftp_systems_are_canonicalized(self):
        request = (
            "Read employee CSV files from SFTP "
            "and store records in PostgreSQL."
        )

        result = self.make_specification(
            request,
            source_systems=[
                {
                    "name": "Employee Data SFTP",
                    "system_type": "unknown",
                },
                {
                    "name": "SFTP",
                    "system_type": "file_transfer",
                },
            ],
        )

        self.assertEqual(len(result["source_systems"]), 1)
        self.assertEqual(result["source_systems"][0]["name"], "SFTP")
        self.assertEqual(
            result["source_systems"][0]["system_type"],
            "file_transfer",
        )

    def test_duplicate_postgresql_systems_are_canonicalized(self):
        request = (
            "Read employee CSV files from SFTP "
            "and store records in PostgreSQL."
        )

        result = self.make_specification(
            request,
            target_systems=[
                {
                    "name": "Employee Data PostgreSQL",
                    "system_type": "unknown",
                },
                {
                    "name": "Postgres",
                    "system_type": "database",
                },
            ],
        )

        self.assertEqual(len(result["target_systems"]), 1)
        self.assertEqual(
            result["target_systems"][0]["name"],
            "PostgreSQL",
        )
        self.assertEqual(
            result["target_systems"][0]["system_type"],
            "database",
        )

    def test_fake_explicit_evidence_is_downgraded(self):
        request = (
            "Read employee CSV files from SFTP "
            "and store valid records in PostgreSQL."
        )

        result = self.make_specification(
            request,
            requirements=[
                {
                    "id": "REQ-001",
                    "category": "functional",
                    "description": (
                        "The developer provided SFTP credentials."
                    ),
                    "evidence_type": "explicit",
                    "confidence": "high",
                    "source_text": (
                        "The developer has provided SFTP credentials."
                    ),
                }
            ],
        )

        requirement = result["requirements"][0]
        self.assertEqual(requirement["evidence_type"], "inferred")
        self.assertEqual(requirement["confidence"], "medium")
        self.assertEqual(requirement["source_text"], "")

    def test_valid_explicit_evidence_is_preserved(self):
        request = (
            "Read employee CSV files from SFTP "
            "and store valid records in PostgreSQL."
        )
        quote = "Read employee CSV files from SFTP"

        result = self.make_specification(
            request,
            requirements=[
                {
                    "id": "REQ-001",
                    "category": "functional",
                    "description": "Read employee CSV files from SFTP.",
                    "evidence_type": "explicit",
                    "confidence": "high",
                    "source_text": quote,
                }
            ],
        )

        requirement = result["requirements"][0]
        self.assertEqual(requirement["evidence_type"], "explicit")
        self.assertEqual(requirement["confidence"], "high")
        self.assertEqual(requirement["source_text"], quote)

    def test_invented_csv_columns_are_removed(self):
        request = (
            "Read employee CSV files from SFTP "
            "and store valid records in PostgreSQL."
        )

        result = self.make_specification(
            request,
            data_formats=[
                {
                    "id": "DATA-001",
                    "name": "Employee CSV",
                    "format": "csv",
                    "columns": [
                        "employee_id",
                        "employee_name",
                        "email",
                        "salary",
                    ],
                }
            ],
        )

        self.assertEqual(result["data_formats"][0]["columns"], [])

    def test_explicit_csv_columns_are_preserved(self):
        request = (
            "Read employee CSV files from SFTP. "
            "The CSV columns are employee_id, employee_name "
            "and email. Store valid records in PostgreSQL."
        )

        result = self.make_specification(
            request,
            data_formats=[
                {
                    "id": "DATA-001",
                    "name": "Employee CSV",
                    "format": "csv",
                    "columns": [
                        "employee_id",
                        "employee_name",
                        "email",
                        "salary",
                    ],
                }
            ],
        )

        self.assertEqual(
            result["data_formats"][0]["columns"],
            ["employee_id", "employee_name", "email"],
        )

    def test_normal_email_notification_does_not_define_error_handling(self):
        request = (
            "Read employee CSV files from SFTP, "
            "validate employee records, store valid records "
            "in PostgreSQL, and send an email notification "
            "after processing."
        )

        result = self.make_specification(request)

        missing_fields = {
            item["field"] for item in result["missing_information"]
        }

        self.assertIn("failure_handling", missing_fields)
        self.assertEqual(result["error_handling_requirements"], [])

    def test_validation_request_requires_failure_behavior(self):
        request = (
            "Read employee CSV files from SFTP, "
            "validate employee records, and store valid records "
            "in PostgreSQL."
        )

        result = self.make_specification(request)

        missing_fields = {
            item["field"] for item in result["missing_information"]
        }

        self.assertIn("failure_handling", missing_fields)

    def test_email_notification_requires_service_recipient_and_condition(self):
        request = (
            "Read employee CSV files from SFTP, "
            "validate employee records, store valid records "
            "in PostgreSQL, and send an email notification "
            "after processing."
        )

        result = self.make_specification(request)

        missing_fields = {
            item["field"] for item in result["missing_information"]
        }

        self.assertIn("email_service_configuration", missing_fields)
        self.assertIn("notification_recipients", missing_fields)
        self.assertIn("notification_condition", missing_fields)

    def test_email_connector_is_marked_as_potential(self):
        request = (
            "Read employee CSV files from SFTP "
            "and send an email notification after processing."
        )

        result = self.make_specification(request)

        email_connectors = [
            item
            for item in result["mulesoft_connectors"]
            if "email" in item["name"].casefold()
        ]

        self.assertEqual(len(email_connectors), 1)
        self.assertFalse(email_connectors[0]["explicit"])

    def test_evidence_summary_uses_normalized_evidence(self):
        request = (
            "Read employee CSV files from SFTP "
            "and store valid records in PostgreSQL."
        )

        result = self.make_specification(
            request,
            requirements=[
                {
                    "id": "REQ-001",
                    "category": "functional",
                    "description": "Read employee CSV files.",
                    "evidence_type": "explicit",
                    "confidence": "high",
                    "source_text": "Read employee CSV files from SFTP",
                },
                {
                    "id": "REQ-002",
                    "category": "functional",
                    "description": "Use supplied SFTP credentials.",
                    "evidence_type": "explicit",
                    "confidence": "high",
                    "source_text": "Credentials have been supplied.",
                },
            ],
        )

        self.assertEqual(
            result["evidence_summary"],
            {
                "explicit_items": 1,
                "inferred_items": 1,
                "unknown_items": 0,
            },
        )

    def test_generic_security_requirement_is_removed(self):
        request = (
            "Read employee CSV files from SFTP "
            "and store valid records in PostgreSQL."
        )

        result = self.make_specification(
            request,
            security_requirements=[
                {
                    "id": "SEC-001",
                    "category": "security",
                    "description": (
                        "Ensure secure authentication and authorization."
                    ),
                    "evidence_type": "unknown",
                    "confidence": "medium",
                    "source_text": "",
                }
            ],
        )

        self.assertEqual(result["security_requirements"], [])

    def test_explicit_security_requirement_is_preserved(self):
        request = (
            "Read employee CSV files from SFTP using OAuth2 "
            "authentication and store records in PostgreSQL."
        )

        result = self.make_specification(
            request,
            security_requirements=[
                {
                    "id": "SEC-001",
                    "category": "security",
                    "description": "Use OAuth2 authentication.",
                    "evidence_type": "explicit",
                    "confidence": "high",
                    "source_text": "using OAuth2 authentication",
                }
            ],
        )

        self.assertEqual(len(result["security_requirements"]), 1)
        self.assertEqual(
            result["security_requirements"][0]["evidence_type"],
            "explicit",
        )

    def test_email_notification_is_not_error_handling(self):
        request = (
            "Read employee CSV files from SFTP and send an email "
            "notification after processing."
        )

        result = self.make_specification(
            request,
            error_handling_requirements=[
                {
                    "id": "ERR-001",
                    "category": "error_handling",
                    "description": (
                        "Send an email notification after processing."
                    ),
                    "evidence_type": "explicit",
                    "confidence": "high",
                    "source_text": (
                        "send an email notification after processing"
                    ),
                }
            ],
        )

        self.assertEqual(result["error_handling_requirements"], [])

    def test_inferred_requirement_is_not_promoted_to_explicit(self):
        request = (
            "Read employee CSV files from SFTP "
            "and store valid records in PostgreSQL."
        )

        result = self.make_specification(
            request,
            requirements=[
                {
                    "id": "REQ-001",
                    "category": "functional",
                    "description": "Read employee CSV files from SFTP.",
                    "evidence_type": "inferred",
                    "confidence": "medium",
                    "source_text": "",
                }
            ],
        )

        requirement = result["requirements"][0]
        self.assertEqual(requirement["evidence_type"], "inferred")
        self.assertEqual(requirement["source_text"], "")

    def test_validation_is_added_to_processing_requirements(self):
        request = (
            "Read employee CSV files from SFTP, "
            "validate employee records, and store valid records "
            "in PostgreSQL."
        )

        result = self.make_specification(request)

        validation_items = [
            item
            for item in result["processing_requirements"]
            if "validat" in item["description"].casefold()
        ]

        self.assertEqual(len(validation_items), 1)
        self.assertEqual(
            validation_items[0]["evidence_type"],
            "explicit",
        )

    def test_duplicate_clarifications_are_removed_by_topic(self):
        request = (
            "Read employee CSV files from SFTP, "
            "validate employee records, and store valid records "
            "in PostgreSQL."
        )

        result = self.make_specification(
            request,
            clarification_questions=[
                {
                    "question": "What validation rules should be applied?",
                    "reason": "Validation rules are missing.",
                    "priority": "high",
                },
                {
                    "question": (
                        "Which mandatory fields must an employee record contain?"
                    ),
                    "reason": "Required fields are not specified.",
                    "priority": "medium",
                },
            ],
        )

        validation_questions = [
            item
            for item in result["clarification_questions"]
            if self.agent._clarification_topic(
                item["question"]
            ) == "validation_rules"
        ]

        self.assertEqual(len(validation_questions), 1)

    def test_unsupported_generic_constraints_are_removed(self):
        request = (
            "Read employee CSV files from SFTP "
            "and store valid records in PostgreSQL."
        )

        result = self.make_specification(
            request,
            constraints=[
                "Handle large volumes of data.",
                "Handle different file formats.",
            ],
        )

        self.assertEqual(result["constraints"], [])


if __name__ == "__main__":
    unittest.main()
