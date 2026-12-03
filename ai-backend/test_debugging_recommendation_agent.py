
from copy import deepcopy

from app.agents.debugging_recommendation_agent import (
    DebuggingRecommendationAgent
)

sample_analysis = {
    "source": "sample-db-error.log",
    "findings": [
        {
            "id": "MADA-LOG-001",
            "severity": "HIGH",
            "mule_error_codes": ["DB:CONNECTIVITY"],
            "java_exceptions": ["java.sql.SQLException"],
            "evidence": "DB:CONNECTIVITY java.sql.SQLException: Connection refused"
        },
        {
            "id": "MADA-LOG-002",
            "severity": "HIGH",
            "mule_error_codes": [],
            "java_exceptions": ["java.lang.NullPointerException"],
            "evidence": "Transform Message NullPointerException"
        },
        {
            "id": "MADA-LOG-003",
            "severity": "HIGH",
            "mule_error_codes": [],
            "java_exceptions": [],
            "evidence": "Unknown runtime error"
        }
    ]
}

original = deepcopy(sample_analysis)

agent = DebuggingRecommendationAgent()
result = agent.analyze(sample_analysis)

assert result["total_findings"] == 3
assert result["findings_with_matched_rules"] == 2
assert result["findings_without_matched_rules"] == 1

db = result["recommendations"][0]

assert "DB:CONNECTIVITY" in db["matched_rules"]
assert "SQLException" in db["matched_rules"]
assert db["possible_causes"]
assert db["components_to_inspect"]
assert db["troubleshooting_steps"]
assert db["verification_steps"]

npe = result["recommendations"][1]
assert "NullPointerException" in npe["matched_rules"]

fallback = result["recommendations"][2]
assert fallback["confidence"] == "low"
assert fallback["troubleshooting_steps"]

assert sample_analysis == original

print("PASS: Database debugging recommendations")
print("PASS: SQLException detection")
print("PASS: NullPointerException recommendations")
print("PASS: Unknown error fallback")
print("PASS: Verification steps generated")
print("PASS: Original analysis was not modified")
print("Matched findings:", result["findings_with_matched_rules"])
print("Unmatched findings:", result["findings_without_matched_rules"])
