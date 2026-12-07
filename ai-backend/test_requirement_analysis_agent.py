
import unittest

from app.agents.requirement_analysis_agent import (
    RequirementAnalysisAgent,
)


class RequirementAnalysisAgentTests(unittest.TestCase):

    def setUp(self):
        self.agent = RequirementAnalysisAgent()

    def test_valid_requirement(self):
        data = {
            "application_name": "Employee Integration",
            "requirements": [
                {
                    "id": "REQ-001",
                    "category": "functional",
                    "description": "Read employee CSV files",
                    "evidence_type": "explicit",
                    "confidence": "high",
                    "source_text": "Read employee CSV files",
                }
            ],
        }

        result = self.agent._validate_and_normalize(
            data,
            "Read employee CSV files",
        )

        self.assertEqual(
            result["application_name"],
            "Employee Integration",
        )
        self.assertEqual(len(result["requirements"]), 1)

    def test_invalid_requirement_category(self):
        data = {
            "requirements": [
                {
                    "category": "invalid_category",
                    "description": "Test requirement",
                }
            ]
        }

        with self.assertRaises(ValueError):
            self.agent._validate_and_normalize(
                data,
                "Test request",
            )

    def test_missing_requirement_description(self):
        data = {
            "requirements": [
                {
                    "category": "functional",
                    "description": "",
                }
            ]
        }

        with self.assertRaises(ValueError):
            self.agent._validate_and_normalize(
                data,
                "Test request",
            )

    def test_invalid_evidence_type(self):
        data = {
            "requirements": [
                {
                    "category": "functional",
                    "description": "Read employee files",
                    "evidence_type": "unverified",
                }
            ]
        }

        with self.assertRaises(ValueError):
            self.agent._validate_and_normalize(
                data,
                "Test request",
            )

    def test_invalid_confidence(self):
        data = {
            "requirements": [
                {
                    "category": "functional",
                    "description": "Read employee files",
                    "confidence": "unknown_level",
                }
            ]
        }

        with self.assertRaises(ValueError):
            self.agent._validate_and_normalize(
                data,
                "Test request",
            )

    def test_invalid_source_system(self):
        data = {
            "source_systems": [
                {
                    "name": "",
                    "system_type": "SFTP",
                }
            ]
        }

        with self.assertRaises(ValueError):
            self.agent._validate_and_normalize(
                data,
                "Test request",
            )

    def test_invalid_clarification_priority(self):
        data = {
            "clarification_questions": [
                {
                    "question": "Which database?",
                    "reason": "Database details are missing",
                    "priority": "urgent",
                }
            ]
        }

        with self.assertRaises(ValueError):
            self.agent._validate_and_normalize(
                data,
                "Test request",
            )

    def test_architecture_readiness_with_missing_information(self):
        data = {
            "missing_information": [
                "PostgreSQL table structure",
            ],
            "ready_for_architecture": True,
        }

        result = self.agent._validate_and_normalize(
            data,
            "Store employee records in PostgreSQL",
        )

        self.assertFalse(result["ready_for_architecture"])

    def test_architecture_readiness_with_clarification(self):
        data = {
            "clarification_questions": [
                {
                    "question": "Which database table?",
                    "reason": "Target table is unknown",
                    "priority": "high",
                }
            ],
            "ready_for_architecture": True,
        }

        result = self.agent._validate_and_normalize(
            data,
            "Store employee records",
        )

        self.assertFalse(result["ready_for_architecture"])

    def test_invalid_list_field(self):
        data = {
            "requirements": "This should be a list",
        }

        with self.assertRaises(TypeError):
            self.agent._validate_and_normalize(
                data,
                "Test request",
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
