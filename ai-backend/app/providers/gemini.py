
import json
import time

from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError


class GeminiProvider:

    MODELS = [
        "gemini-2.5-flash",
        "gemini-3.8-flash"
    ]

    API_URL = (
        "https://generativelanguage.googleapis.com/v1beta/"
        "models/{model}:generateContent"
    )

    DEFAULT_MAX_OUTPUT_TOKENS = 2048

    def __init__(self, api_key=None):
        self.api_key = api_key

    def list_models(self):
        return self.MODELS

    def test_connection(self):

        if not self.api_key:
            raise RuntimeError(
                "Gemini API key is missing."
            )

        return True

    def generate_response(
        self,
        messages,
        model,
        max_output_tokens=None
    ):

        if not self.api_key:
            raise RuntimeError(
                "Gemini API key is not configured. "
                "Enter your API key in the MADA UI."
            )

        if model not in self.MODELS:
            raise RuntimeError(
                "Unsupported Gemini model: " + str(model)
            )

        output_limit = (
            max_output_tokens
            if max_output_tokens is not None
            else self.DEFAULT_MAX_OUTPUT_TOKENS
        )

        if (
            isinstance(output_limit, bool)
            or not isinstance(output_limit, int)
            or output_limit <= 0
        ):
            raise ValueError(
                "max_output_tokens must be a positive integer."
            )

        contents = []
        system_instructions = []

        for item in messages:

            role = item.get("role", "user")
            content = item.get("content", "")

            if not isinstance(content, str):
                content = str(content)

            if role == "system":
                system_instructions.append(content)
                continue

            gemini_role = (
                "model" if role == "assistant" else "user"
            )

            contents.append({
                "role": gemini_role,
                "parts": [
                    {
                        "text": content
                    }
                ]
            })

        if not contents:
            raise RuntimeError(
                "No user or assistant messages were provided to Gemini."
            )

        payload = {
            "contents": contents,
            "generationConfig": {
                "temperature": 0.2,
                "maxOutputTokens": output_limit
            }
        }

        if system_instructions:
            payload["systemInstruction"] = {
                "parts": [
                    {
                        "text": "\n\n".join(system_instructions)
                    }
                ]
            }

        url = self.API_URL.format(model=model)

        request = Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "x-goog-api-key": self.api_key
            },
            method="POST"
        )

        max_attempts = 3

        for attempt in range(max_attempts):

            try:

                print(
                    f"[MADA] Gemini request attempt "
                    f"{attempt + 1}/{max_attempts}"
                )

                with urlopen(
                    request,
                    timeout=180
                ) as response:

                    result = json.loads(
                        response.read().decode("utf-8")
                    )

                candidates = result.get("candidates", [])

                if not candidates:
                    raise RuntimeError(
                        "Gemini returned no response candidates."
                    )

                candidate = candidates[0]

                finish_reason = candidate.get("finishReason")

                if finish_reason == "MAX_TOKENS":
                    raise RuntimeError(
                        "Gemini response was truncated because it "
                        "reached the output token limit. Increase "
                        "the limit or simplify the requirement."
                    )

                if finish_reason in ("SAFETY", "RECITATION"):
                    raise RuntimeError(
                        "Gemini could not complete the response. "
                        "Finish reason: " + finish_reason
                    )

                parts = (
                    candidate
                    .get("content", {})
                    .get("parts", [])
                )

                answer = "\n".join(
                    part.get("text", "")
                    for part in parts
                    if isinstance(part, dict)
                    and isinstance(part.get("text"), str)
                    and part.get("text")
                )

                if not answer.strip():
                    raise RuntimeError(
                        "Gemini returned an empty response."
                    )

                return answer.strip()

            except HTTPError as error:

                retryable_errors = (
                    429,
                    500,
                    502,
                    503,
                    504
                )

                if (
                    error.code in retryable_errors
                    and attempt < max_attempts - 1
                ):

                    wait_seconds = 2 ** (attempt + 1)

                    print(
                        f"[MADA] Gemini returned HTTP "
                        f"{error.code}. Retrying in "
                        f"{wait_seconds} seconds..."
                    )

                    time.sleep(wait_seconds)
                    continue

                raise RuntimeError(
                    f"Gemini API error ({error.code}). "
                    "Check your API key, model access and request."
                ) from None

            except URLError:
                raise RuntimeError(
                    "Could not connect to Gemini. "
                    "Check your network connection."
                ) from None

            except TimeoutError:
                raise RuntimeError(
                    "Gemini request timed out after 180 seconds. "
                    "Please try again."
                ) from None

            except json.JSONDecodeError:
                raise RuntimeError(
                    "Gemini returned an invalid JSON response."
                ) from None

        raise RuntimeError(
            "Gemini is temporarily unavailable after "
            "multiple attempts. Please try again later."
        )
