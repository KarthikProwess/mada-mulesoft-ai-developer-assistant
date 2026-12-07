
"""
MADA Requirement Analysis Agent - Provider Integration Tests.

Tests provider interaction without real API calls,
API keys, or external network access.
"""

import json
import unittest

from app.agents.requirement_analysis_agent import (
    RequirementAnalysisAgent,
)

from app.prompts.requirement_analysis_prompt import (
    REQUIREMENT_ANALYSIS_SYSTEM_PROMPT,
)


class MockAIProvider:
    """Mock provider for testing RequirementAnalysisAgent."""

    def __init__(self, response=None, error=None):
        self.response = response
        self.error = error
        self.called = False
        self.received_messages = None
        self.received_model = None
        self.received_max_output_tokens = None

    def generate_response(
        self,
        messages,
        model,
        max_output_tokens=None,
    ):
        self.called = True
        self.received_messages = messages
        self.received_model = model
        self.received_max_output_tokens = max_output_tokens

        if self.error:
            raise self.error

        return self.response


def create_valid_ai_response():
    """Return a valid AI-generated requirement specification."""

    return {
        "application_name": "Employee Integration",
        "business_objectives": [
            "Automate employee data integration."
        ],
        "requirements": [
            {
                "id": "REQ-001",
                "category": "functional",
                "description": "Read employee CSV files from SFTP.",
                "evidence_type": "explicit",
                "confidence": "high",
                "source_text": "Read employee CSV files from SFTP.",
            },
            {
                "id": "REQ-002",
                "category": "integration",
                "description": "Store valid employee records in PostgreSQL.",
                "evidence_type": "explicit",
                "confidence": "high",
                "source_text": "Store valid employee records in PostgreSQL.",
            },
        ],
        "source_systems": [
            {
                "name": "SFTP",
                "system_type": "file_transfer",
                "evidence_type": "explicit",
                "description": "Employee CSV file source.",
            }
        ],
        "target_systems": [
            {
                "name": "PostgreSQL",
                "system_type": "database",
                "evidence_type": "explicit",
                "description": "Stores valid employee records.",
            }
        ],
        "missing_information": [],
        "clarification_questions": [],
        "analysis_status": "completed",
        "ready_for_architecture": True,
    }


class RequirementProviderIntegrationTests(unittest.TestCase):

    def setUp(self):
        self.agent = RequirementAnalysisAgent()

        self.requirement_text = (
            "Read employee CSV files from SFTP, validate "
            "employee records, and store valid records "
            "in PostgreSQL."
        )

        self.model = "mock-requirement-model"

    def create_provider(self, response=None, error=None):
        return MockAIProvider(
            response=response,
            error=error,
        )

    def test_provider_receives_4096_output_tokens(self):
        provider = self.create_provider(
            response=json.dumps(create_valid_ai_response())
        )

        result = self.agent.analyze(
            self.requirement_text,
            provider,
            self.model,
        )

        self.assertTrue(result["success"])

        self.assertEqual(
            provider.received_max_output_tokens,
            4096,
        )

    def test_provider_receives_selected_model(self):
        provider = self.create_provider(
            response=json.dumps(create_valid_ai_response())
        )

        result = self.agent.analyze(
            self.requirement_text,
            provider,
            self.model,
        )

        self.assertTrue(result["success"])

        self.assertEqual(
            provider.received_model,
            self.model,
        )

    def test_provider_receives_correct_messages(self):
        provider = self.create_provider(
            response=json.dumps(create_valid_ai_response())
        )

        result = self.agent.analyze(
            self.requirement_text,
            provider,
            self.model,
        )

        self.assertTrue(result["success"])
        self.assertIsNotNone(provider.received_messages)

        messages = provider.received_messages

        self.assertEqual(len(messages), 2)

        self.assertEqual(
            messages[0]["role"],
            "system",
        )

        self.assertEqual(
            messages[0]["content"],
            REQUIREMENT_ANALYSIS_SYSTEM_PROMPT,
        )

        self.assertEqual(
            messages[1]["role"],
            "user",
        )

        self.assertIn(
            self.requirement_text,
            messages[1]["content"],
        )

    def test_model_name_is_trimmed(self):
        provider = self.create_provider(
            response=json.dumps(create_valid_ai_response())
        )

        result = self.agent.analyze(
            self.requirement_text,
            provider,
            "  " + self.model + "  ",
        )

        self.assertTrue(result["success"])

        self.assertEqual(
            provider.received_model,
            self.model,
        )

    def test_string_provider_response(self):
        provider = self.create_provider(
            response=json.dumps(create_valid_ai_response())
        )

        result = self.agent.analyze(
            self.requirement_text,
            provider,
            self.model,
        )

        self.assertTrue(result["success"])

        specification = result["specification"]

        self.assertEqual(
            specification["application_name"],
            "Employee Integration",
        )

        self.assertEqual(
            len(specification["requirements"]),
            2,
        )

    def test_dictionary_content_provider_response(self):
        provider = self.create_provider(
            response={
                "content": json.dumps(
                    create_valid_ai_response()
                )
            }
        )

        result = self.agent.analyze(
            self.requirement_text,
            provider,
            self.model,
        )

        self.assertTrue(result["success"])

        self.assertEqual(
            result["specification"]["application_name"],
            "Employee Integration",
        )

    def test_dictionary_text_provider_response(self):
        provider = self.create_provider(
            response={
                "text": json.dumps(
                    create_valid_ai_response()
                )
            }
        )

        result = self.agent.analyze(
            self.requirement_text,
            provider,
            self.model,
        )

        self.assertTrue(result["success"])

        self.assertEqual(
            result["specification"]["application_name"],
            "Employee Integration",
        )

    def test_empty_provider_response(self):
        provider = self.create_provider(response="")

        result = self.agent.analyze(
            self.requirement_text,
            provider,
            self.model,
        )

        self.assertFalse(result["success"])
        self.assertIsNone(result["specification"])

        self.assertIn(
            "empty response",
            result["error"].lower(),
        )

    def test_unsupported_provider_response_format(self):
        provider = self.create_provider(
            response=["unexpected", "response"]
        )

        result = self.agent.analyze(
            self.requirement_text,
            provider,
            self.model,
        )

        self.assertFalse(result["success"])

        self.assertIn(
            "Unsupported AI provider response format",
            result["error"],
        )

    def test_malformed_json_response(self):
        provider = self.create_provider(
            response='{"application_name": "Employee Integration"'
        )

        result = self.agent.analyze(
            self.requirement_text,
            provider,
            self.model,
        )

        self.assertFalse(result["success"])

        self.assertIn(
            "valid JSON object",
            result["error"],
        )

    def test_json_array_response_is_rejected(self):
        provider = self.create_provider(
            response='[{"application_name": "Employee Integration"}]'
        )

        result = self.agent.analyze(
            self.requirement_text,
            provider,
            self.model,
        )

        self.assertFalse(result["success"])

        self.assertIn(
            "JSON array",
            result["error"],
        )

    def test_provider_exception_is_handled(self):
        provider = self.create_provider(
            error=RuntimeError("Mock provider failure")
        )

        result = self.agent.analyze(
            self.requirement_text,
            provider,
            self.model,
        )

        self.assertFalse(result["success"])
        self.assertIsNone(result["specification"])

        self.assertIn(
            "Mock provider failure",
            result["error"],
        )

    def test_missing_information_prevents_architecture_readiness(self):
        ai_response = create_valid_ai_response()

        ai_response["missing_information"] = [
            "PostgreSQL table structure is unknown."
        ]

        ai_response["ready_for_architecture"] = True

        provider = self.create_provider(
            response=json.dumps(ai_response)
        )

        result = self.agent.analyze(
            self.requirement_text,
            provider,
            self.model,
        )

        self.assertTrue(result["success"])

        self.assertFalse(
            result["specification"]["ready_for_architecture"]
        )

    def test_clarification_prevents_architecture_readiness(self):
        ai_response = create_valid_ai_response()

        ai_response["clarification_questions"] = [
            {
                "question": "Which PostgreSQL table should be used?",
                "reason": "The target table was not specified.",
                "priority": "high",
            }
        ]

        ai_response["ready_for_architecture"] = True

        provider = self.create_provider(
            response=json.dumps(ai_response)
        )

        result = self.agent.analyze(
            self.requirement_text,
            provider,
            self.model,
        )

        self.assertTrue(result["success"])

        self.assertFalse(
            result["specification"]["ready_for_architecture"]
        )

    def test_invalid_requirement_input_does_not_call_provider(self):
        provider = self.create_provider(
            response=json.dumps(create_valid_ai_response())
        )

        result = self.agent.analyze(
            "   ",
            provider,
            self.model,
        )

        self.assertFalse(result["success"])
        self.assertFalse(provider.called)

    def test_missing_provider_does_not_make_request(self):
        result = self.agent.analyze(
            self.requirement_text,
            None,
            self.model,
        )

        self.assertFalse(result["success"])

        self.assertIn(
            "provider is required",
            result["error"].lower(),
        )

    def test_invalid_model_does_not_call_provider(self):
        provider = self.create_provider(
            response=json.dumps(create_valid_ai_response())
        )

        result = self.agent.analyze(
            self.requirement_text,
            provider,
            "   ",
        )

        self.assertFalse(result["success"])
        self.assertFalse(provider.called)


if __name__ == "__main__":
    unittest.main(verbosity=2)
