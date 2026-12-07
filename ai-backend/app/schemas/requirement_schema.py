
"""
MADA Requirement Specification Schema.

Defines the structured output produced by the
Requirement Analysis Agent.

Uses standard Python only.
"""

from typing import Any


SCHEMA_VERSION = "1.0"

REQUIREMENT_CATEGORIES = (
    "business",
    "functional",
    "non_functional",
    "technical",
    "integration",
    "security",
    "error_handling",
    "data",
)

CONFIDENCE_LEVELS = (
    "high",
    "medium",
    "low",
)

EVIDENCE_TYPES = (
    "explicit",
    "inferred",
    "unknown",
)

PRIORITY_LEVELS = (
    "high",
    "medium",
    "low",
)


def create_requirement_item(
    requirement_id: str,
    category: str,
    description: str,
    evidence_type: str = "explicit",
    confidence: str = "high",
    source_text: str = "",
) -> dict[str, Any]:
    """Create one normalized requirement item."""

    if category not in REQUIREMENT_CATEGORIES:
        raise ValueError(
            f"Unsupported requirement category: {category}"
        )

    if evidence_type not in EVIDENCE_TYPES:
        raise ValueError(
            f"Unsupported evidence type: {evidence_type}"
        )

    if confidence not in CONFIDENCE_LEVELS:
        raise ValueError(
            f"Unsupported confidence level: {confidence}"
        )

    if not isinstance(requirement_id, str) or not requirement_id.strip():
        raise ValueError("Requirement ID is required.")

    if not isinstance(description, str) or not description.strip():
        raise ValueError("Requirement description is required.")

    if not isinstance(source_text, str):
        raise TypeError("Requirement source_text must be a string.")

    return {
        "id": requirement_id.strip(),
        "category": category,
        "description": description.strip(),
        "evidence_type": evidence_type,
        "confidence": confidence,
        "source_text": source_text.strip(),
    }


def create_system_item(
    name: str,
    system_type: str,
    evidence_type: str = "explicit",
    description: str = "",
) -> dict[str, str]:
    """Create a source or target system entry."""

    if not isinstance(name, str) or not name.strip():
        raise ValueError("System name is required.")

    if not isinstance(system_type, str) or not system_type.strip():
        raise ValueError("System type is required.")

    if evidence_type not in EVIDENCE_TYPES:
        raise ValueError(
            f"Unsupported evidence type: {evidence_type}"
        )

    if not isinstance(description, str):
        raise TypeError("System description must be a string.")

    return {
        "name": name.strip(),
        "system_type": system_type.strip(),
        "evidence_type": evidence_type,
        "description": description.strip(),
    }


def create_missing_information_item(
    field: str,
    description: str,
    impact: str,
    priority: str = "medium",
    evidence_type: str = "unknown",
) -> dict[str, str]:
    """Create a normalized missing-information entry."""

    if not isinstance(field, str) or not field.strip():
        raise ValueError("Missing-information field is required.")

    if not isinstance(description, str) or not description.strip():
        raise ValueError(
            "Missing-information description is required."
        )

    if not isinstance(impact, str):
        raise TypeError("Missing-information impact must be a string.")

    if priority not in PRIORITY_LEVELS:
        raise ValueError("Invalid missing-information priority.")

    if evidence_type not in EVIDENCE_TYPES:
        raise ValueError(
            "Invalid missing-information evidence type."
        )

    return {
        "field": field.strip(),
        "description": description.strip(),
        "impact": impact.strip(),
        "priority": priority,
        "evidence_type": evidence_type,
    }


def create_clarification_item(
    question: str,
    reason: str,
    priority: str = "medium",
) -> dict[str, str]:
    """Create a question for missing requirement information."""

    if priority not in PRIORITY_LEVELS:
        raise ValueError("Invalid clarification priority.")

    if not isinstance(question, str) or not question.strip():
        raise ValueError("Clarification question is required.")

    if not isinstance(reason, str):
        raise TypeError("Clarification reason must be a string.")

    return {
        "question": question.strip(),
        "reason": reason.strip(),
        "priority": priority,
    }


def create_requirement_specification(
    original_request: str,
    application_name: str = "",
) -> dict[str, Any]:
    """Create an empty requirement specification."""

    if not isinstance(original_request, str):
        raise TypeError("Original request must be a string.")

    if not original_request.strip():
        raise ValueError("Developer requirement cannot be empty.")

    if not isinstance(application_name, str):
        raise TypeError("Application name must be a string.")

    return {
        "schema_version": SCHEMA_VERSION,
        "application_name": application_name.strip(),
        "original_request": original_request.strip(),
        "business_objectives": [],
        "requirements": [],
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
            "explicit_items": 0,
            "inferred_items": 0,
            "unknown_items": 0,
        },
        "analysis_status": "pending",
        "ready_for_architecture": False,
    }
