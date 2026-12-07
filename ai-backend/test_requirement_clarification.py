
import unittest

from app.agents.requirement_analysis_agent import (
    RequirementAnalysisAgent,
)


class RequirementClarificationTests(unittest.TestCase):

    def setUp(self):
        self.agent = RequirementAnalysisAgent()

    def create_ai_response(self):
        return {
            "application_name": "Employee Integration",
            "business_objectives": [
                "Integrate employee information."
            ],
            "requirements": [
                {
                    "id": "REQ-001",
                    "category": "business",
                    "description": "Integrate employee information.",
                    "evidence_type": "explicit",
                    "confidence": "high",
                    "source_text": "employee integration",
                }
            ],
            "source_systems": [],
            "target_systems": [],
            "data_formats": [],
            "mulesoft_connectors": [],
            "processing_requirements": [],
            "error_handling_requirements": [],
            "security_requirements": [],
            "assumptions": [],
            "missing_information": [],
            "clarification_questions": [],
            "constraints": [],
            "acceptance_criteria": [],
            "evidence_summary": {
                "explicit_items": 1,
                "inferred_items": 0,
                "unknown_items": 0,
            },
            "analysis_status": "completed",
            "ready_for_architecture": True,
        }

    def analyze_response(self, request, response=None):
        if response is None:
            response = self.create_ai_response()

        return self.agent._validate_and_normalize(
            response,
            request,
        )

    def test_vague_request_identifies_missing_source_and_target(self):
        result = self.analyze_response(
            "Build an employee integration."
        )

        fields = {
            item["field"]
            for item in result["missing_information"]
        }

        self.assertIn("source_system", fields)
        self.assertIn("target_system", fields)
        self.assertFalse(result["ready_for_architecture"])
        self.assertEqual(
            result["analysis_status"],
            "needs_clarification",
        )

    def test_file_request_identifies_missing_file_structure(self):
        result = self.analyze_response(
            "Read employee CSV files from SFTP and store records "
            "in PostgreSQL."
        )

        fields = {
            item["field"]
            for item in result["missing_information"]
        }

        self.assertIn("file_structure", fields)
        self.assertFalse(result["ready_for_architecture"])

    def test_validation_request_identifies_missing_validation_rules(self):
        result = self.analyze_response(
            "Read employee CSV files from SFTP, validate records, "
            "and store valid records in PostgreSQL."
        )

        fields = {
            item["field"]
            for item in result["missing_information"]
        }

        self.assertIn("validation_rules", fields)

    def test_invalid_record_request_identifies_failure_behavior(self):
        result = self.analyze_response(
            "Read employee records from SFTP and process invalid records "
            "before storing them in PostgreSQL."
        )

        fields = {
            item["field"]
            for item in result["missing_information"]
        }

        self.assertIn("failure_handling", fields)

    def test_file_request_identifies_missing_processing_trigger(self):
        result = self.analyze_response(
            "Read employee CSV files from SFTP and store records "
            "in PostgreSQL."
        )

        fields = {
            item["field"]
            for item in result["missing_information"]
        }

        self.assertIn("processing_trigger", fields)

    def test_ai_readiness_claim_is_overridden(self):
        response = self.create_ai_response()
        response["ready_for_architecture"] = True

        result = self.agent._validate_and_normalize(
            response,
            "Build an employee integration.",
        )

        self.assertFalse(result["ready_for_architecture"])

    def test_missing_information_is_structured(self):
        response = self.create_ai_response()
        response["missing_information"] = [
            {
                "field": "database_table",
                "description": "The target table is unknown.",
                "impact": "Database mapping cannot be finalized.",
                "priority": "high",
                "evidence_type": "unknown",
            }
        ]

        result = self.agent._validate_and_normalize(
            response,
            "Read employee data from SFTP and store it in PostgreSQL.",
        )

        item = next(
            item
            for item in result["missing_information"]
            if item["field"] == "database_table"
        )

        self.assertEqual(item["priority"], "high")
        self.assertEqual(item["evidence_type"], "unknown")
        self.assertFalse(result["ready_for_architecture"])

    def test_legacy_string_missing_information_is_supported(self):
        response = self.create_ai_response()
        response["missing_information"] = [
            "The target database table is unknown."
        ]

        result = self.agent._validate_and_normalize(
            response,
            "Read employee data from SFTP and store it in PostgreSQL.",
        )

        self.assertTrue(result["missing_information"])
        self.assertEqual(
            result["missing_information"][0]["evidence_type"],
            "unknown",
        )

    def test_duplicate_deterministic_missing_fields_are_not_added(self):
        response = self.create_ai_response()
        response["missing_information"] = [
            {
                "field": "source_system",
                "description": "Source details are missing.",
                "impact": "The source connector cannot be finalized.",
                "priority": "high",
                "evidence_type": "unknown",
            }
        ]

        result = self.agent._validate_and_normalize(
            response,
            "Build an employee integration.",
        )

        source_items = [
            item
            for item in result["missing_information"]
            if item["field"] == "source_system"
        ]

        self.assertEqual(len(source_items), 1)

    def test_clarification_questions_have_required_fields(self):
        result = self.analyze_response(
            "Build an employee integration."
        )

        self.assertTrue(result["clarification_questions"])

        for question in result["clarification_questions"]:
            self.assertIn("question", question)
            self.assertIn("reason", question)
            self.assertIn("priority", question)

    def test_missing_information_has_required_fields(self):
        result = self.analyze_response(
            "Build an employee integration."
        )

        self.assertTrue(result["missing_information"])

        for item in result["missing_information"]:
            self.assertIn("field", item)
            self.assertIn("description", item)
            self.assertIn("impact", item)
            self.assertIn("priority", item)
            self.assertIn("evidence_type", item)


    def test_postgresql_source_and_sftp_target(self):
        result = self.analyze_response(
            "Read employee records from PostgreSQL and write them to SFTP."
        )

        fields = {
            item["field"]
            for item in result["missing_information"]
        }

        self.assertNotIn("source_system", fields)
        self.assertNotIn("target_system", fields)

    def test_sftp_source_and_postgresql_target(self):
        result = self.analyze_response(
            "Read employee records from SFTP and store them in PostgreSQL."
        )

        fields = {
            item["field"]
            for item in result["missing_information"]
        }

        self.assertNotIn("source_system", fields)
        self.assertNotIn("target_system", fields)

    def test_source_without_target_is_detected(self):
        result = self.analyze_response(
            "Read employee records from PostgreSQL."
        )

        fields = {
            item["field"]
            for item in result["missing_information"]
        }

        self.assertNotIn("source_system", fields)
        self.assertIn("target_system", fields)

    def test_target_without_source_is_detected(self):
        result = self.analyze_response(
            "Write employee records to SFTP."
        )

        fields = {
            item["field"]
            for item in result["missing_information"]
        }

        self.assertIn("source_system", fields)
        self.assertNotIn("target_system", fields)



if __name__ == "__main__":
    unittest.main()
