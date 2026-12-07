
from app.agents.requirement_analysis_agent import RequirementAnalysisAgent


agent = RequirementAnalysisAgent()


def run_test(name, response, should_pass):
    try:
        result = agent._parse_json_response(response)

        if not should_pass:
            print(f"FAIL: {name} - Expected an error")
            return

        print(f"PASS: {name} - Parsed successfully")

    except (ValueError, TypeError, KeyError) as exc:
        if should_pass:
            print(f"FAIL: {name} - Unexpected error: {exc}")
        else:
            print(f"PASS: {name} - Error handled: {exc}")


# Test 1: Normal JSON
run_test(
    "Normal JSON",
    '{"application_name": "Employee Integration", "requirements": []}',
    True
)

# Test 2: JSON inside Markdown code fences
run_test(
    "Markdown-wrapped JSON",
    '```json\n{"application_name": "Employee Integration", "requirements": []}\n```',
    True
)

# Test 3: Invalid JSON
run_test(
    "Invalid JSON",
    '{"application_name": "Employee Integration"',
    False
)

# Test 4: Empty response
run_test(
    "Empty response",
    '',
    False
)

# Test 5: JSON array instead of JSON object
run_test(
    "JSON array",
    '[{"application_name": "Employee Integration"}]',
    False
)
